"""
Job management API endpoints
"""
from flask import Blueprint, request, jsonify

from models.database import DatabaseManager
from repositories.job_repository import JobRepository, JobRepositoryError
from services.document_processor import DocumentProcessor, DocumentProcessingError
from services.skill_extractor import SkillExtractor
from config import Config

jobs_bp = Blueprint('jobs', __name__)

# Initialize services
doc_processor = DocumentProcessor()
skill_extractor = SkillExtractor()


@jobs_bp.route('/', methods=['POST'])
def create_job():
    """
    Create a new job description.
    
    Expected JSON body:
        - title: Job title (required)
        - description: Job description text (required)
        - company: Company name (optional)
        - process: Whether to process the description (extract skills, etc.) (default: true)
    
    Returns:
        JSON response with created job information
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
        
        # Validate required fields
        title = data.get('title')
        description = data.get('description')
        
        if not title:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'title is required'
                }
            }), 400
        
        if not description:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'description is required'
                }
            }), 400
        
        company = data.get('company')
        process = data.get('process', True)
        
        raw_text = description
        processed_text = None
        required_skills = None
        
        # Process description if requested
        if process:
            try:
                # Preprocess text
                processed_text = doc_processor.preprocess_text(description)
                
                # Extract skills
                extracted_skills = skill_extractor.extract_skills(description)
                required_skills = [
                    {
                        'name': skill.name,
                        'normalized_name': skill.normalized_name,
                        'category': skill.category,
                        'importance_score': skill.confidence
                    }
                    for skill in extracted_skills
                ]
            except (DocumentProcessingError, Exception) as e:
                # Log error but continue without processing
                print(f"Warning: Failed to process job description: {str(e)}")
                processed_text = description
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            job_repo = JobRepository(session)
            
            # Create job
            job = job_repo.create_job(
                title=title,
                description=description,
                company=company,
                raw_text=raw_text,
                processed_text=processed_text,
                required_skills=required_skills
            )
            
            # Get skills for response
            skills = job_repo.get_job_skills(job.id) if required_skills else []
            
            # Build response
            response = {
                'id': job.id,
                'title': job.title,
                'company': job.company,
                'description': job.description,
                'created_at': job.created_at.isoformat() if job.created_at else None,
                'updated_at': job.updated_at.isoformat() if job.updated_at else None,
                'version': job.version,
                'processed': process,
                'skills_count': len(skills),
                'skills': skills[:10],  # Return first 10 skills
                'message': 'Job created successfully'
            }
            
            return jsonify(response), 201
            
        except JobRepositoryError as e:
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


@jobs_bp.route('/', methods=['GET'])
def list_jobs():
    """
    List all job descriptions with filtering and pagination.
    
    Query parameters:
        - page: Page number (default: 1)
        - page_size: Items per page (default: 20)
        - search: Search term for title or description
        - company: Filter by company name
        - order_by: Field to order by (default: created_at)
        - order_desc: Order descending (default: true)
    
    Returns:
        JSON response with list of jobs and pagination info
    """
    try:
        # Get query parameters
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        search = request.args.get('search')
        company = request.args.get('company')
        order_by = request.args.get('order_by', 'created_at')
        order_desc = request.args.get('order_desc', 'true').lower() == 'true'
        
        # Validate parameters
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 20
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            job_repo = JobRepository(session)
            jobs, total_count = job_repo.list_jobs(
                page=page,
                page_size=page_size,
                search=search,
                company=company,
                order_by=order_by,
                order_desc=order_desc
            )
            
            # Build response
            job_list = []
            for job in jobs:
                job_list.append({
                    'id': job.id,
                    'title': job.title,
                    'company': job.company,
                    'description': job.description[:200] + '...' if len(job.description) > 200 else job.description,
                    'created_at': job.created_at.isoformat() if job.created_at else None,
                    'updated_at': job.updated_at.isoformat() if job.updated_at else None,
                    'version': job.version
                })
            
            total_pages = (total_count + page_size - 1) // page_size
            
            response = {
                'jobs': job_list,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total_count': total_count,
                    'total_pages': total_pages,
                    'has_next': page < total_pages,
                    'has_prev': page > 1
                }
            }
            
            return jsonify(response), 200
            
        except JobRepositoryError as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        finally:
            session.close()
    
    except ValueError as e:
        return jsonify({
            'error': {
                'code': 'INVALID_PARAMETER',
                'message': f'Invalid parameter value: {str(e)}'
            }
        }), 400
    except Exception as e:
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'An unexpected error occurred: {str(e)}'
            }
        }), 500


@jobs_bp.route('/<job_id>', methods=['GET'])
def get_job(job_id):
    """
    Get job description details by ID.
    
    Query parameters:
        - include_skills: Whether to include full skills list (default: true)
    
    Returns:
        JSON response with job details
    """
    try:
        include_skills = request.args.get('include_skills', 'true').lower() == 'true'
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            job_repo = JobRepository(session)
            job = job_repo.get_job(job_id)
            
            if not job:
                return jsonify({
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': f'Job with ID {job_id} not found'
                    }
                }), 404
            
            # Build response
            response = {
                'id': job.id,
                'title': job.title,
                'company': job.company,
                'description': job.description,
                'created_at': job.created_at.isoformat() if job.created_at else None,
                'updated_at': job.updated_at.isoformat() if job.updated_at else None,
                'version': job.version,
                'has_processed_text': bool(job.processed_text)
            }
            
            # Include skills if requested
            if include_skills:
                skills = job_repo.get_job_skills(job_id)
                response['skills'] = skills
                response['skills_count'] = len(skills)
            
            return jsonify(response), 200
            
        except JobRepositoryError as e:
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


@jobs_bp.route('/<job_id>', methods=['PUT'])
def update_job(job_id):
    """
    Update a job description.
    
    Expected JSON body:
        - title: New job title (optional)
        - description: New job description (optional)
        - company: New company name (optional)
        - reprocess: Whether to reprocess the description (default: false)
    
    Returns:
        JSON response with updated job information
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
        
        title = data.get('title')
        description = data.get('description')
        company = data.get('company')
        reprocess = data.get('reprocess', False)
        
        # At least one field must be provided
        if not any([title, description, company]):
            return jsonify({
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'At least one field (title, description, or company) must be provided'
                }
            }), 400
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            job_repo = JobRepository(session)
            
            # Check if job exists
            existing_job = job_repo.get_job(job_id)
            if not existing_job:
                return jsonify({
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': f'Job with ID {job_id} not found'
                    }
                }), 404
            
            processed_text = None
            required_skills = None
            
            # Reprocess if requested and description is being updated
            if reprocess and description:
                try:
                    # Preprocess text
                    processed_text = doc_processor.preprocess_text(description)
                    
                    # Extract skills
                    extracted_skills = skill_extractor.extract_skills(description)
                    required_skills = [
                        {
                            'name': skill.name,
                            'normalized_name': skill.normalized_name,
                            'category': skill.category,
                            'importance_score': skill.confidence
                        }
                        for skill in extracted_skills
                    ]
                except (DocumentProcessingError, Exception) as e:
                    # Log error but continue without processing
                    print(f"Warning: Failed to process job description: {str(e)}")
                    processed_text = description
            
            # Update job
            job = job_repo.update_job(
                job_id=job_id,
                title=title,
                description=description,
                company=company,
                processed_text=processed_text,
                required_skills=required_skills,
                increment_version=True
            )
            
            # Get skills for response
            skills = job_repo.get_job_skills(job.id)
            
            # Build response
            response = {
                'id': job.id,
                'title': job.title,
                'company': job.company,
                'description': job.description,
                'created_at': job.created_at.isoformat() if job.created_at else None,
                'updated_at': job.updated_at.isoformat() if job.updated_at else None,
                'version': job.version,
                'skills_count': len(skills),
                'skills': skills[:10],  # Return first 10 skills
                'message': 'Job updated successfully'
            }
            
            return jsonify(response), 200
            
        except JobRepositoryError as e:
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


@jobs_bp.route('/<job_id>', methods=['DELETE'])
def delete_job(job_id):
    """
    Delete a job description.
    
    Returns:
        JSON response confirming deletion
    """
    try:
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            job_repo = JobRepository(session)
            
            # Delete job
            deleted = job_repo.delete_job(job_id)
            
            if not deleted:
                return jsonify({
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': f'Job with ID {job_id} not found'
                    }
                }), 404
            
            return jsonify({
                'message': 'Job deleted successfully',
                'id': job_id
            }), 200
            
        except JobRepositoryError as e:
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
