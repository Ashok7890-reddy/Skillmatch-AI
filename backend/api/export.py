"""
Export API endpoints for generating PDF and CSV reports
"""
from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
import io

from models.database import DatabaseManager
from repositories.match_result_repository import MatchResultRepository, MatchResultRepositoryError
from repositories.job_repository import JobRepository, JobRepositoryError
from services.export_service import ExportService, ExportServiceError
from services.report_formatter import ReportFormatter, ReportFormatterError
from services.analytics_engine import AnalyticsEngine, AnalyticsEngineError
from config import Config

export_bp = Blueprint('export', __name__)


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


@export_bp.route('/matches/pdf', methods=['POST'])
def export_matches_pdf():
    """
    Export match results as a PDF report.
    
    Expected JSON body:
        - job_id: ID of the job to export matches for (required)
        - limit: Maximum number of results to include (optional, default: all)
        - min_score: Minimum match score filter (optional)
        - include_job_info: Whether to include job description details (optional, default: true)
        - title: Custom report title (optional)
    
    Returns:
        PDF file download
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
        
        # Get parameters
        job_id = data.get('job_id')
        if not job_id:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'job_id is required'
                }
            }), 400
        
        limit = data.get('limit')
        min_score = data.get('min_score')
        include_job_info = data.get('include_job_info', True)
        custom_title = data.get('title')
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            match_repo = MatchResultRepository(session)
            job_repo = JobRepository(session)
            export_service = ExportService()
            formatter = ReportFormatter()
            
            # Get job information
            job_info = None
            if include_job_info:
                job = job_repo.get_job(job_id)
                if job:
                    job_info = formatter.format_job_info(job)
                    # Truncate description for display
                    if len(job_info['description']) > 200:
                        job_info['description'] = job_info['description'][:200] + '...'
            
            # Get match results
            matches = match_repo.get_matches_by_job(
                job_id=job_id,
                limit=limit,
                min_score=min_score,
                order_by_score=True
            )
            
            if not matches:
                return jsonify({
                    'error': {
                        'code': 'NO_DATA',
                        'message': f'No match results found for job {job_id}'
                    }
                }), 404
            
            # Format match results for export using ReportFormatter
            match_results = formatter.format_match_results(matches, include_metadata=True)
            
            # Prepare metadata
            metadata = {
                'title': custom_title or f'Match Results Report - {job_info.get("title") if job_info else "Job " + job_id}'
            }
            
            # Generate PDF
            pdf_content = export_service.generate_matches_pdf(
                match_results=match_results,
                job_info=job_info,
                metadata=metadata
            )
            
            # Create a BytesIO object to send the file
            pdf_buffer = io.BytesIO(pdf_content)
            pdf_buffer.seek(0)
            
            # Generate filename
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f'match_results_{job_id}_{timestamp}.pdf'
            
            return send_file(
                pdf_buffer,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=filename
            )
            
        except (MatchResultRepositoryError, JobRepositoryError) as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        except ExportServiceError as e:
            return jsonify({
                'error': {
                    'code': 'EXPORT_ERROR',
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


@export_bp.route('/matches/csv', methods=['POST'])
def export_matches_csv():
    """
    Export match results as a CSV file.
    
    Expected JSON body:
        - job_id: ID of the job to export matches for (required)
        - limit: Maximum number of results to include (optional, default: all)
        - min_score: Minimum match score filter (optional)
        - include_skills: Whether to include matched/missing skills columns (optional, default: true)
    
    Returns:
        CSV file download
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
        
        # Get parameters
        job_id = data.get('job_id')
        if not job_id:
            return jsonify({
                'error': {
                    'code': 'MISSING_PARAMETER',
                    'message': 'job_id is required'
                }
            }), 400
        
        limit = data.get('limit')
        min_score = data.get('min_score')
        include_skills = data.get('include_skills', True)
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            match_repo = MatchResultRepository(session)
            export_service = ExportService()
            formatter = ReportFormatter()
            
            # Get match results
            matches = match_repo.get_matches_by_job(
                job_id=job_id,
                limit=limit,
                min_score=min_score,
                order_by_score=True
            )
            
            if not matches:
                return jsonify({
                    'error': {
                        'code': 'NO_DATA',
                        'message': f'No match results found for job {job_id}'
                    }
                }), 404
            
            # Format match results for export using ReportFormatter
            match_results = formatter.format_match_results(matches, include_metadata=True)
            
            # Add detailed skills if requested
            if include_skills:
                for i, match in enumerate(matches):
                    details = match_repo.get_match_details(match.id)
                    if details:
                        match_results[i]['matched_skills'] = details.get('matched_skills', [])
                        match_results[i]['missing_skills'] = details.get('missing_skills', [])
            
            # Generate CSV
            csv_content = export_service.generate_matches_csv(
                match_results=match_results,
                include_skills=include_skills
            )
            
            # Create a StringIO object to send the file
            csv_buffer = io.StringIO(csv_content)
            csv_buffer.seek(0)
            
            # Convert to BytesIO for send_file
            bytes_buffer = io.BytesIO(csv_buffer.getvalue().encode('utf-8'))
            bytes_buffer.seek(0)
            
            # Generate filename
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f'match_results_{job_id}_{timestamp}.csv'
            
            return send_file(
                bytes_buffer,
                mimetype='text/csv',
                as_attachment=True,
                download_name=filename
            )
            
        except MatchResultRepositoryError as e:
            return jsonify({
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        except ExportServiceError as e:
            return jsonify({
                'error': {
                    'code': 'EXPORT_ERROR',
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


@export_bp.route('/analytics/pdf', methods=['POST'])
def export_analytics_pdf():
    """
    Export analytics data as a PDF report.
    
    Expected JSON body:
        - include_top_skills: Whether to include top skills section (optional, default: true)
        - include_candidate_stats: Whether to include candidate statistics (optional, default: true)
        - include_match_distribution: Whether to include match score distribution (optional, default: true)
        - start_date: Filter by date >= start_date in YYYY-MM-DD format (optional)
        - end_date: Filter by date <= end_date in YYYY-MM-DD format (optional)
        - job_id: Filter by specific job (optional)
        - title: Custom report title (optional)
        - top_skills_limit: Number of top skills to include (optional, default: 20)
    
    Returns:
        PDF file download
    """
    try:
        data = request.get_json() or {}
        
        # Get parameters
        include_top_skills = data.get('include_top_skills', True)
        include_candidate_stats = data.get('include_candidate_stats', True)
        include_match_distribution = data.get('include_match_distribution', True)
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        job_id = data.get('job_id')
        custom_title = data.get('title')
        top_skills_limit = data.get('top_skills_limit', 20)
        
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
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            analytics_engine = AnalyticsEngine(session)
            export_service = ExportService()
            formatter = ReportFormatter()
            
            # Collect analytics data
            analytics_data = {}
            
            # Get top skills
            if include_top_skills:
                top_skills = analytics_engine.get_top_skills(
                    limit=top_skills_limit,
                    source='resumes',
                    start_date=start_date,
                    end_date=end_date
                )
                analytics_data['top_skills'] = top_skills
            
            # Get candidate statistics
            if include_candidate_stats:
                candidate_stats = analytics_engine.get_candidate_statistics(
                    job_id=job_id,
                    start_date=start_date,
                    end_date=end_date
                )
                analytics_data['candidate_stats'] = candidate_stats
            
            # Get match score distribution
            if include_match_distribution:
                distribution = analytics_engine.get_match_score_distribution(
                    job_id=job_id,
                    start_date=start_date,
                    end_date=end_date,
                    bucket_size=10
                )
                analytics_data['match_distribution'] = distribution
            
            # Check if we have any data
            if not analytics_data:
                return jsonify({
                    'error': {
                        'code': 'NO_DATA',
                        'message': 'No analytics data available for the specified filters'
                    }
                }), 404
            
            # Format analytics data using ReportFormatter
            analytics_data = formatter.format_analytics_data(analytics_data, include_metadata=True)
            
            # Prepare metadata
            metadata = {
                'title': custom_title or 'SkillMatch AI Analytics Report',
                'start_date': start_date.strftime('%Y-%m-%d') if start_date else 'N/A',
                'end_date': end_date.strftime('%Y-%m-%d') if end_date else 'N/A'
            }
            
            # Generate PDF
            pdf_content = export_service.generate_analytics_pdf(
                analytics_data=analytics_data,
                metadata=metadata
            )
            
            # Create a BytesIO object to send the file
            pdf_buffer = io.BytesIO(pdf_content)
            pdf_buffer.seek(0)
            
            # Generate filename
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f'analytics_report_{timestamp}.pdf'
            
            return send_file(
                pdf_buffer,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=filename
            )
            
        except AnalyticsEngineError as e:
            return jsonify({
                'error': {
                    'code': 'ANALYTICS_ERROR',
                    'message': e.message,
                    'details': e.details
                }
            }), 500
        except ExportServiceError as e:
            return jsonify({
                'error': {
                    'code': 'EXPORT_ERROR',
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
