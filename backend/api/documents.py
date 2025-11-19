"""
Document upload and management API endpoints
"""
import os
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path

from models.database import DatabaseManager
from repositories.resume_repository import ResumeRepository, ResumeRepositoryError
from services.document_processor import DocumentProcessor, DocumentProcessingError
from config import Config

documents_bp = Blueprint('documents', __name__)

# Initialize document processor
doc_processor = DocumentProcessor(max_file_size_mb=Config.MAX_CONTENT_LENGTH // (1024 * 1024))

# Ensure upload folder exists
UPLOAD_FOLDER = Config.UPLOAD_FOLDER
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@documents_bp.route('/upload', methods=['POST'])
def upload_document():
    """
    Upload a document (resume) for processing.
    
    Expected form data:
        - file: The document file (PDF, TXT, or DOCX)
        - candidate_name: Name of the candidate (optional, will extract from filename if not provided)
        - process: Whether to process the document immediately (default: true)
    
    Returns:
        JSON response with document ID and metadata
    """
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({
                'error': {
                    'code': 'NO_FILE',
                    'message': 'No file provided in request'
                }
            }), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({
                'error': {
                    'code': 'EMPTY_FILENAME',
                    'message': 'No file selected'
                }
            }), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'error': {
                    'code': 'INVALID_FILE_FORMAT',
                    'message': 'Unsupported file format. Please upload PDF, TXT, or DOCX files.',
                    'details': {
                        'uploaded_format': Path(file.filename).suffix,
                        'supported_formats': list(Config.ALLOWED_EXTENSIONS)
                    }
                }
            }), 400
        
        # Get candidate name from form or filename
        candidate_name = request.form.get('candidate_name')
        if not candidate_name:
            # Extract from filename (remove extension)
            candidate_name = Path(file.filename).stem.replace('_', ' ').replace('-', ' ')
        
        # Secure the filename and save
        filename = secure_filename(file.filename)
        # Add timestamp to avoid collisions
        from datetime import datetime
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        file_path = UPLOAD_FOLDER / unique_filename
        
        # Save file
        file.save(str(file_path))
        
        # Process document if requested (default: true)
        process = request.form.get('process', 'true').lower() == 'true'
        
        raw_text = None
        processed_text = None
        
        if process:
            try:
                # Process the document
                result = doc_processor.process_document(str(file_path))
                raw_text = result['raw_text']
                processed_text = result['processed_text']
            except DocumentProcessingError as e:
                # Clean up file if processing fails
                if file_path.exists():
                    file_path.unlink()
                
                return jsonify({
                    'error': {
                        'code': 'PROCESSING_ERROR',
                        'message': e.message,
                        'details': e.details
                    }
                }), 422
        
        # Save to database
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            resume_repo = ResumeRepository(session)
            resume = resume_repo.create(
                candidate_name=candidate_name,
                file_path=str(file_path),
                raw_text=raw_text,
                processed_text=processed_text
            )
            
            # Build response
            response = {
                'id': resume.id,
                'candidate_name': resume.candidate_name,
                'file_path': resume.file_path,
                'uploaded_at': resume.uploaded_at.isoformat() if resume.uploaded_at else None,
                'processed': process,
                'message': 'Document uploaded successfully'
            }
            
            if process:
                response['text_length'] = len(raw_text) if raw_text else 0
                response['processed_text_length'] = len(processed_text) if processed_text else 0
            
            return jsonify(response), 201
            
        except ResumeRepositoryError as e:
            # Clean up file if database save fails
            if file_path.exists():
                file_path.unlink()
            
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


@documents_bp.route('/<document_id>', methods=['GET'])
def get_document(document_id):
    """
    Retrieve document information by ID.
    
    Args:
        document_id: Document (resume) identifier
    
    Returns:
        JSON response with document metadata
    """
    try:
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            resume_repo = ResumeRepository(session)
            resume = resume_repo.get_by_id(document_id)
            
            if not resume:
                return jsonify({
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': f'Document with ID {document_id} not found'
                    }
                }), 404
            
            # Get skills if available
            skills = resume_repo.get_resume_skills(document_id)
            
            response = {
                'id': resume.id,
                'candidate_name': resume.candidate_name,
                'file_path': resume.file_path,
                'uploaded_at': resume.uploaded_at.isoformat() if resume.uploaded_at else None,
                'has_raw_text': bool(resume.raw_text),
                'has_processed_text': bool(resume.processed_text),
                'raw_text_length': len(resume.raw_text) if resume.raw_text else 0,
                'processed_text_length': len(resume.processed_text) if resume.processed_text else 0,
                'skills_count': len(skills),
                'skills': skills[:10]  # Return first 10 skills
            }
            
            # Include full text if requested
            if request.args.get('include_text', 'false').lower() == 'true':
                response['raw_text'] = resume.raw_text
                response['processed_text'] = resume.processed_text
            
            return jsonify(response), 200
            
        except ResumeRepositoryError as e:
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


@documents_bp.route('/<document_id>', methods=['DELETE'])
def delete_document(document_id):
    """
    Delete a document by ID.
    
    Args:
        document_id: Document (resume) identifier
    
    Returns:
        JSON response confirming deletion
    """
    try:
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            resume_repo = ResumeRepository(session)
            
            # Get resume to find file path
            resume = resume_repo.get_by_id(document_id)
            
            if not resume:
                return jsonify({
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': f'Document with ID {document_id} not found'
                    }
                }), 404
            
            # Delete file from filesystem
            file_path = Path(resume.file_path)
            if file_path.exists():
                try:
                    file_path.unlink()
                except Exception as e:
                    # Log error but continue with database deletion
                    print(f"Warning: Failed to delete file {file_path}: {str(e)}")
            
            # Delete from database
            deleted = resume_repo.delete(document_id)
            
            if deleted:
                return jsonify({
                    'message': 'Document deleted successfully',
                    'id': document_id
                }), 200
            else:
                return jsonify({
                    'error': {
                        'code': 'DELETE_FAILED',
                        'message': 'Failed to delete document'
                    }
                }), 500
            
        except ResumeRepositoryError as e:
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


@documents_bp.route('/', methods=['GET'])
def list_documents():
    """
    List all documents with pagination and search.
    
    Query parameters:
        - page: Page number (default: 1)
        - page_size: Items per page (default: 20)
        - search: Search term for candidate name
        - order_by: Field to order by (default: uploaded_at)
        - order_desc: Order descending (default: true)
    
    Returns:
        JSON response with list of documents and pagination info
    """
    try:
        # Get query parameters
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        search = request.args.get('search')
        order_by = request.args.get('order_by', 'uploaded_at')
        order_desc = request.args.get('order_desc', 'true').lower() == 'true'
        
        # Validate parameters
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 20
        
        db_manager = DatabaseManager(Config.SQLALCHEMY_DATABASE_URI)
        session = db_manager.get_session()
        
        try:
            resume_repo = ResumeRepository(session)
            resumes, total_count = resume_repo.list_all(
                page=page,
                page_size=page_size,
                search=search,
                order_by=order_by,
                order_desc=order_desc
            )
            
            # Build response
            documents = []
            for resume in resumes:
                documents.append({
                    'id': resume.id,
                    'candidate_name': resume.candidate_name,
                    'uploaded_at': resume.uploaded_at.isoformat() if resume.uploaded_at else None,
                    'has_processed_text': bool(resume.processed_text)
                })
            
            total_pages = (total_count + page_size - 1) // page_size
            
            response = {
                'documents': documents,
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
            
        except ResumeRepositoryError as e:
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
