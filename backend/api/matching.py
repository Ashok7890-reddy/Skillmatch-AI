"""
Matching API endpoints for resume-job matching operations
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import sys
from contextlib import contextmanager

from models.database import DatabaseManager
from repositories.resume_repository import ResumeRepository, ResumeRepositoryError
from repositories.job_repository import JobRepository, JobRepositoryError
from repositories.match_result_repository import MatchResultRepository, MatchResultRepositoryError
from services.matching_engine import MatchingEngine, MatchingEngineError
from services.skill_extractor import SkillExtractor
from config import Config

matching_bp = Blueprint('matching', __name__)

# Initialize matching engine
matching_engine = MatchingEngine()


class TimeoutError(Exception):
    """Timeout exception"""
    pass


@contextmanager
def timeout(seconds):
    """Context manager for timeout handling (simplified for cross-platform compatibility)"""
    # Note: signal.SIGALRM is not available on Windows
    # For production, consider using threading.Timer or multiprocessing with timeout
    # For now, we'll just yield without timeout enforcement on Windows
    try:
        yield
    finally:
        pass


@matching_bp.route('/single', methods=['POST'])
def match_single():
    """
    Match a single resume to a job description.
    
    Expected JSON body:
        - resume_id: ID of the resume to match
        - job_id: ID of the job description to match against
        OR
        - resume_text: Raw resume text (if resume_id not provided)
        - job_text: Raw job description text (if job_id not provided)
        - save_result: Whether to save the match result to database (default: true)
    
    Returns:
        JSON response with match results
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body must be JSON'
                }
            }), 400
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            resume_repo = ResumeRepository(session)
            job_repo = JobRepository(session)
            match_repo = MatchResultRepository(session)
            
            # Get resume data
            resume_id = data.get('resume_id')
            resume_text = data.get('resume_text')
            
            if resume_id:
                resume = resume_repo.get_by_id(resume_id)
                if not resume:
                    return jsonify({
                        'error': {
                            'code': 'NOT_FOUND',
                            'message': f'Resume with ID {resume_id} not found'
                        }
                    }), 404
                
                resume_text = resume.processed_text or resume.raw_text
                if not resume_text:
                    return jsonify({
                        'error': {
                            'code': 'NO_TEXT',
                            'message': 'Resume has no text content'
                        }
                    }), 400
            elif not resume_text:
                return jsonify({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': 'Either resume_id or resume_text must be provided'
                    }
                }), 400
            
            # Get job data
            job_id = data.get('job_id')
            job_text = data.get('job_text')
            
            if job_id:
                job = job_repo.get_job(job_id)
                if not job:
                    return jsonify({
                        'error': {
                            'code': 'NOT_FOUND',
                            'message': f'Job with ID {job_id} not found'
                        }
                    }), 404
                
                job_text = job.processed_text or job.raw_text or job.description
                if not job_text:
                    return jsonify({
                        'error': {
                            'code': 'NO_TEXT',
                            'message': 'Job description has no text content'
                        }
                    }), 400
            elif not job_text:
                return jsonify({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': 'Either job_id or job_text must be provided'
                    }
                }), 400
            
            # Perform matching with timeout
            try:
                with timeout(60):  # 60 second timeout
                    match_result = matching_engine.match_resume_to_job(
                        resume_text=resume_text,
                        job_text=job_text,
                        resume_id=resume_id or 'temp',
                        job_id=job_id or 'temp'
                    )
            except TimeoutError as e:
                return jsonify({
                    'error': {
                        'code': 'TIMEOUT',
                        'message': str(e)
                    }
                }), 408
            
            # Save result if requested and IDs are available
            save_result = data.get('save_result', True)
            if save_result and resume_id and job_id:
                try:
                    match_repo.save_match_result(match_result)
                except MatchResultRepositoryError as e:
                    # Log error but still return the match result
                    print(f"Warning: Failed to save match result: {e.message}")
            
            # Build response
            response = {
                'match_result': match_result.to_dict(),
                'summary': matching_engine.get_match_summary(match_result)
            }
            
            return jsonify(response), 200
            
        except (ResumeRepositoryError, JobRepositoryError, MatchResultRepositoryError) as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        except MatchingEngineError as e:
            return jsonify({
                'error': {
                    'code': 'MATCHING_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 422
        finally:
            session.close()
    
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'An unexpected error occurred: {str(e)}'
            }
        }), 500


@matching_bp.route('/batch', methods=['POST'])
def match_batch():
    """
    Match multiple resumes to a single job description.
    
    Expected JSON body:
        - resume_ids: List of resume IDs to match
        - job_id: ID of the job description to match against
        OR
        - job_text: Raw job description text (if job_id not provided)
        - save_results: Whether to save match results to database (default: true)
        - use_parallel: Whether to use parallel processing (default: true)
    
    Returns:
        JSON response with ranked match results
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body must be JSON'
                }
            }), 400
        
        # Get resume IDs
        resume_ids = data.get('resume_ids', [])
        if not resume_ids or not isinstance(resume_ids, list):
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': 'resume_ids must be a non-empty list'
                }
            }), 400
        
        if len(resume_ids) > 50:
            return jsonify({
                'error': {
                    'code': 'TOO_MANY_RESUMES',
                    'message': 'Maximum 50 resumes can be processed at once'
                }
            }), 400
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            resume_repo = ResumeRepository(session)
            job_repo = JobRepository(session)
            match_repo = MatchResultRepository(session)
            
            # Get job data
            job_id = data.get('job_id')
            job_text = data.get('job_text')
            
            if job_id:
                job = job_repo.get_job(job_id)
                if not job:
                    return jsonify({
                        'error': {
                            'code': 'NOT_FOUND',
                            'message': f'Job with ID {job_id} not found'
                        }
                    }), 404
                
                job_text = job.processed_text or job.raw_text or job.description
                if not job_text:
                    return jsonify({
                        'error': {
                            'code': 'NO_TEXT',
                            'message': 'Job description has no text content'
                        }
                    }), 400
            elif not job_text:
                return jsonify({
                    'error': {
                        'code': 'MISSING_PARAMETER',
                        'message': 'Either job_id or job_text must be provided'
                    }
                }), 400
            
            # Fetch all resumes
            resume_texts = []
            for rid in resume_ids:
                resume = resume_repo.get_by_id(rid)
                if not resume:
                    return jsonify({
                        'error': {
                            'code': 'NOT_FOUND',
                            'message': f'Resume with ID {rid} not found'
                        }
                    }), 404
                
                text = resume.processed_text or resume.raw_text
                if not text:
                    return jsonify({
                        'error': {
                            'code': 'NO_TEXT',
                            'message': f'Resume {rid} has no text content'
                        }
                    }), 400
                
                resume_texts.append((rid, text))
            
            # Perform batch matching with timeout
            use_parallel = data.get('use_parallel', True)
            
            try:
                with timeout(60):  # 60 second timeout
                    match_results = matching_engine.rank_candidates(
                        resume_texts=resume_texts,
                        job_text=job_text,
                        job_id=job_id or 'temp',
                        use_parallel=use_parallel
                    )
            except TimeoutError as e:
                return jsonify({
                    'error': {
                        'code': 'TIMEOUT',
                        'message': str(e),
                        'details': {
                            'processed_count': 0,
                            'total_count': len(resume_ids)
                        }
                    }
                }), 408
            
            # Save results if requested and job_id is available
            save_results = data.get('save_results', True)
            if save_results and job_id:
                for match_result in match_results:
                    try:
                        match_repo.save_match_result(match_result)
                    except MatchResultRepositoryError as e:
                        # Log error but continue
                        print(f"Warning: Failed to save match result: {e.message}")
            
            # Build response
            response = {
                'match_results': [mr.to_dict() for mr in match_results],
                'summary': {
                    'total_candidates': len(match_results),
                    'strong_matches': sum(1 for mr in match_results if mr.match_score >= 80),
                    'good_matches': sum(1 for mr in match_results if 60 <= mr.match_score < 80),
                    'moderate_matches': sum(1 for mr in match_results if 40 <= mr.match_score < 60),
                    'weak_matches': sum(1 for mr in match_results if mr.match_score < 40),
                    'average_score': sum(mr.match_score for mr in match_results) / len(match_results) if match_results else 0
                }
            }
            
            return jsonify(response), 200
            
        except (ResumeRepositoryError, JobRepositoryError, MatchResultRepositoryError) as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        except MatchingEngineError as e:
            return jsonify({
                'error': {
                    'code': 'MATCHING_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 422
        finally:
            session.close()
    
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'An unexpected error occurred: {str(e)}'
            }
        }), 500


@matching_bp.route('/results/<job_id>', methods=['GET'])
def get_match_results(job_id):
    """
    Get all match results for a specific job.
    
    Query parameters:
        - limit: Maximum number of results (optional)
        - min_score: Minimum match score filter (optional)
        - max_score: Maximum match score filter (optional)
    
    Returns:
        JSON response with list of match results
    """
    try:
        # Get query parameters
        limit = request.args.get('limit', type=int)
        min_score = request.args.get('min_score', type=float)
        max_score = request.args.get('max_score', type=float)
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            match_repo = MatchResultRepository(session)
            
            # Get match results
            matches = match_repo.get_matches_by_job(
                job_id=job_id,
                limit=limit,
                min_score=min_score,
                max_score=max_score,
                order_by_score=True
            )
            
            if not matches:
                return jsonify({
                    'job_id': job_id,
                    'matches': [],
                    'count': 0
                }), 200
            
            # Build response
            match_list = []
            for match in matches:
                match_list.append({
                    'id': match.id,
                    'resume_id': match.resume_id,
                    'candidate_name': match.resume.candidate_name if match.resume else None,
                    'match_score': match.match_score,
                    'skill_overlap_percentage': match.skill_overlap_percentage,
                    'qualification_level': match.qualification_level,
                    'created_at': match.created_at.isoformat() if match.created_at else None
                })
            
            response = {
                'job_id': job_id,
                'matches': match_list,
                'count': len(match_list)
            }
            
            return jsonify(response), 200
            
        except MatchResultRepositoryError as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        finally:
            session.close()
    
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'An unexpected error occurred: {str(e)}'
            }
        }), 500


@matching_bp.route('/details/<match_id>', methods=['GET'])
def get_match_details(match_id):
    """
    Get detailed match analysis for a specific match result.
    
    Returns:
        JSON response with detailed match information
    """
    try:
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            match_repo = MatchResultRepository(session)
            
            # Get match details
            details = match_repo.get_match_details(match_id)
            
            if not details:
                return jsonify({
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': f'Match result with ID {match_id} not found'
                    }
                }), 404
            
            return jsonify(details), 200
            
        except MatchResultRepositoryError as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        finally:
            session.close()
    
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'An unexpected error occurred: {str(e)}'
            }
        }), 500
