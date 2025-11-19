"""
Analytics API endpoints for insights and statistics
"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta

from models.database import DatabaseManager
from services.analytics_engine import AnalyticsEngine, AnalyticsEngineError
from config import Config

analytics_bp = Blueprint('analytics', __name__)


def parse_date(date_str: str) -> datetime:
    """
    Parse date string in ISO format.
    
    Args:
        date_str: Date string in format 'YYYY-MM-DD' or 'YYYY-MM-DDTHH:MM:SS'
        
    Returns:
        datetime object
        
    Raises:
        ValueError: If date format is invalid
    """
    try:
        # Try ISO format with time
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except ValueError:
        try:
            # Try date only format
            return datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            raise ValueError(f"Invalid date format: {date_str}. Use YYYY-MM-DD or ISO format.")


@analytics_bp.route('/skills/top', methods=['GET'])
def get_top_skills():
    """
    Get the most frequently occurring skills.
    
    Query parameters:
        - limit: Maximum number of skills to return (default: 10, max: 100)
        - source: Data source ('resumes', 'jobs', or 'all', default: 'resumes')
        - category: Filter by skill category (optional)
        - start_date: Filter by date >= start_date in YYYY-MM-DD format (optional)
        - end_date: Filter by date <= end_date in YYYY-MM-DD format (optional)
    
    Returns:
        JSON response with top skills and their frequencies
    """
    try:
        # Get query parameters
        limit = int(request.args.get('limit', 10))
        source = request.args.get('source', 'resumes')
        category = request.args.get('category')
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        
        # Validate parameters
        if limit < 1 or limit > 100:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': 'limit must be between 1 and 100'
                }
            }), 400
        
        if source not in ['resumes', 'jobs', 'all']:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': "source must be 'resumes', 'jobs', or 'all'"
                }
            }), 400
        
        # Parse dates
        start_date = None
        end_date = None
        
        try:
            if start_date_str:
                start_date = parse_date(start_date_str)
            if end_date_str:
                end_date = parse_date(end_date_str)
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'INVALID_DATE_FORMAT',
                    'message': str(e)
                }
            }), 400
        
        # Get analytics
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            analytics_engine = AnalyticsEngine(session)
            
            top_skills = analytics_engine.get_top_skills(
                limit=limit,
                source=source,
                category=category,
                start_date=start_date,
                end_date=end_date
            )
            
            response = {
                'skills': top_skills,
                'count': len(top_skills),
                'filters': {
                    'source': source,
                    'category': category,
                    'start_date': start_date.isoformat() if start_date else None,
                    'end_date': end_date.isoformat() if end_date else None
                }
            }
            
            return jsonify(response), 200
            
        except AnalyticsEngineError as e:
            return jsonify({
                'error': {
                    'code': 'ANALYTICS_ERROR',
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


@analytics_bp.route('/skills/trends', methods=['GET'])
def get_skill_trends():
    """
    Get skill demand trends over time.
    
    Query parameters:
        - start_date: Start date in YYYY-MM-DD format (default: 90 days ago)
        - end_date: End date in YYYY-MM-DD format (default: today)
        - interval: Time interval ('day', 'week', 'month', default: 'week')
        - source: Data source ('resumes', 'jobs', default: 'jobs')
        - top_n: Number of top skills to track (default: 10, max: 20)
    
    Returns:
        JSON response with skill trend data over time
    """
    try:
        # Get query parameters
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        interval = request.args.get('interval', 'week')
        source = request.args.get('source', 'jobs')
        top_n = int(request.args.get('top_n', 10))
        
        # Validate parameters
        if interval not in ['day', 'week', 'month']:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': "interval must be 'day', 'week', or 'month'"
                }
            }), 400
        
        if source not in ['resumes', 'jobs']:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': "source must be 'resumes' or 'jobs'"
                }
            }), 400
        
        if top_n < 1 or top_n > 20:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': 'top_n must be between 1 and 20'
                }
            }), 400
        
        # Parse dates
        start_date = None
        end_date = None
        
        try:
            if start_date_str:
                start_date = parse_date(start_date_str)
            else:
                # Default to 90 days ago
                end_date = datetime.utcnow() if not end_date_str else parse_date(end_date_str)
                start_date = end_date - timedelta(days=90)
            
            if end_date_str:
                end_date = parse_date(end_date_str)
            elif not end_date:
                end_date = datetime.utcnow()
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'INVALID_DATE_FORMAT',
                    'message': str(e)
                }
            }), 400
        
        # Get analytics
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            analytics_engine = AnalyticsEngine(session)
            
            trends = analytics_engine.get_skill_trends(
                start_date=start_date,
                end_date=end_date,
                interval=interval,
                source=source,
                top_n=top_n
            )
            
            response = {
                'trends': trends,
                'filters': {
                    'start_date': start_date.isoformat() if start_date else None,
                    'end_date': end_date.isoformat() if end_date else None,
                    'interval': interval,
                    'source': source,
                    'top_n': top_n
                }
            }
            
            return jsonify(response), 200
            
        except AnalyticsEngineError as e:
            return jsonify({
                'error': {
                    'code': 'ANALYTICS_ERROR',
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


@analytics_bp.route('/candidates/stats', methods=['GET'])
def get_candidate_statistics():
    """
    Get candidate pool statistics.
    
    Query parameters:
        - job_id: Filter by specific job (optional)
        - start_date: Filter by date >= start_date in YYYY-MM-DD format (optional)
        - end_date: Filter by date <= end_date in YYYY-MM-DD format (optional)
    
    Returns:
        JSON response with candidate statistics including:
        - Total candidates and resumes processed
        - Average match score
        - Match score distribution
        - Unique skills count
        - Average skills per resume
    """
    try:
        # Get query parameters
        job_id = request.args.get('job_id')
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        
        # Parse dates
        start_date = None
        end_date = None
        
        try:
            if start_date_str:
                start_date = parse_date(start_date_str)
            if end_date_str:
                end_date = parse_date(end_date_str)
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'INVALID_DATE_FORMAT',
                    'message': str(e)
                }
            }), 400
        
        # Get analytics
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            analytics_engine = AnalyticsEngine(session)
            
            stats = analytics_engine.get_candidate_statistics(
                job_id=job_id,
                start_date=start_date,
                end_date=end_date
            )
            
            response = {
                'statistics': stats,
                'filters': {
                    'job_id': job_id,
                    'start_date': start_date.isoformat() if start_date else None,
                    'end_date': end_date.isoformat() if end_date else None
                }
            }
            
            return jsonify(response), 200
            
        except AnalyticsEngineError as e:
            return jsonify({
                'error': {
                    'code': 'ANALYTICS_ERROR',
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


@analytics_bp.route('/matches/distribution', methods=['GET'])
def get_match_score_distribution():
    """
    Get match score distribution in buckets.
    
    Query parameters:
        - job_id: Filter by specific job (optional)
        - start_date: Filter by date >= start_date in YYYY-MM-DD format (optional)
        - end_date: Filter by date <= end_date in YYYY-MM-DD format (optional)
        - bucket_size: Size of score buckets (default: 10, e.g., 0-10, 10-20, ...)
    
    Returns:
        JSON response with match score distribution data
    """
    try:
        # Get query parameters
        job_id = request.args.get('job_id')
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        bucket_size = int(request.args.get('bucket_size', 10))
        
        # Validate bucket_size
        if bucket_size < 1 or bucket_size > 50:
            return jsonify({
                'error': {
                    'code': 'INVALID_PARAMETER',
                    'message': 'bucket_size must be between 1 and 50'
                }
            }), 400
        
        # Parse dates
        start_date = None
        end_date = None
        
        try:
            if start_date_str:
                start_date = parse_date(start_date_str)
            if end_date_str:
                end_date = parse_date(end_date_str)
        except ValueError as e:
            return jsonify({
                'error': {
                    'code': 'INVALID_DATE_FORMAT',
                    'message': str(e)
                }
            }), 400
        
        # Get analytics
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            analytics_engine = AnalyticsEngine(session)
            
            distribution = analytics_engine.get_match_score_distribution(
                job_id=job_id,
                start_date=start_date,
                end_date=end_date,
                bucket_size=bucket_size
            )
            
            response = {
                'distribution': distribution,
                'filters': {
                    'job_id': job_id,
                    'start_date': start_date.isoformat() if start_date else None,
                    'end_date': end_date.isoformat() if end_date else None,
                    'bucket_size': bucket_size
                }
            }
            
            return jsonify(response), 200
            
        except AnalyticsEngineError as e:
            return jsonify({
                'error': {
                    'code': 'ANALYTICS_ERROR',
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