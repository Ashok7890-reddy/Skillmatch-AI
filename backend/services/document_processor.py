"""
DocumentProcessor class for handling document validation, text extraction, and preprocessing.
Integrates text extraction and preprocessing pipelines.
"""

from typing import Dict, Optional
from .text_extraction import (
    extract_text_from_pdf,
    extract_text_from_txt,
    extract_text_from_docx,
    detect_file_type,
    validate_file,
    TextExtractionError
)
from .text_preprocessing import preprocess_pipeline


class DocumentProcessingError(Exception):
    """Custom exception for document processing errors."""
    def __init__(self, message: str, file_path: str = None, details: dict = None):
        self.message = message
        self.file_path = file_path
        self.details = details or {}
        super().__init__(self.message)


class DocumentProcessor:
    """
    Main document processor class that handles validation, extraction, and preprocessing.
    """
    
    def __init__(self, max_file_size_mb: int = 10):
        """
        Initialize DocumentProcessor.
        
        Args:
            max_file_size_mb: Maximum allowed file size in megabytes (default: 10MB)
        """
        self.max_file_size_mb = max_file_size_mb
        self.supported_formats = ['.pdf', '.txt', '.docx']
    
    def validate_document(self, file_path: str) -> Dict[str, any]:
        """
        Validate document format and size.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary with validation results including file_type and file_size_mb
            
        Raises:
            DocumentProcessingError: If validation fails
        """
        try:
            # Validate file
            validate_file(file_path, max_size_mb=self.max_file_size_mb)
            
            # Detect file type
            file_type = detect_file_type(file_path)
            
            # Get file size
            import os
            file_size_bytes = os.path.getsize(file_path)
            file_size_mb = round(file_size_bytes / (1024 * 1024), 2)
            
            return {
                'valid': True,
                'file_type': file_type,
                'file_size_mb': file_size_mb,
                'file_path': file_path
            }
            
        except TextExtractionError as e:
            raise DocumentProcessingError(
                message=e.message,
                file_path=e.file_path,
                details=e.details
            )
        except Exception as e:
            raise DocumentProcessingError(
                message=f"Validation failed: {str(e)}",
                file_path=file_path
            )
    
    def extract_text(self, file_path: str, file_type: Optional[str] = None) -> str:
        """
        Extract text from document, routing to appropriate extractor based on file type.
        
        Args:
            file_path: Path to the document file
            file_type: Optional file type ('pdf', 'txt', 'docx'). If not provided, will be detected.
            
        Returns:
            Extracted text as string
            
        Raises:
            DocumentProcessingError: If extraction fails
        """
        try:
            # Detect file type if not provided
            if file_type is None:
                file_type = detect_file_type(file_path)
            
            # Route to appropriate extractor
            if file_type == 'pdf':
                text = extract_text_from_pdf(file_path)
            elif file_type == 'txt':
                text = extract_text_from_txt(file_path)
            elif file_type == 'docx':
                text = extract_text_from_docx(file_path)
            else:
                raise DocumentProcessingError(
                    message=f"Unsupported file type: {file_type}",
                    file_path=file_path,
                    details={
                        'file_type': file_type,
                        'supported_formats': self.supported_formats
                    }
                )
            
            if not text or not text.strip():
                raise DocumentProcessingError(
                    message="Extracted text is empty",
                    file_path=file_path,
                    details={'file_type': file_type}
                )
            
            return text
            
        except TextExtractionError as e:
            raise DocumentProcessingError(
                message=e.message,
                file_path=e.file_path,
                details=e.details
            )
        except DocumentProcessingError:
            raise
        except Exception as e:
            raise DocumentProcessingError(
                message=f"Text extraction failed: {str(e)}",
                file_path=file_path,
                details={'error_type': type(e).__name__}
            )
    
    def preprocess_text(self, text: str, remove_stopwords: bool = True, 
                       apply_lemmatization: bool = True) -> str:
        """
        Preprocess text using the preprocessing pipeline.
        
        Args:
            text: Input text to preprocess
            remove_stopwords: Whether to remove stopwords (default: True)
            apply_lemmatization: Whether to apply lemmatization (default: True)
            
        Returns:
            Preprocessed text as string
            
        Raises:
            DocumentProcessingError: If preprocessing fails
        """
        try:
            if not text or not text.strip():
                raise DocumentProcessingError(
                    message="Input text is empty",
                    details={'text_length': len(text) if text else 0}
                )
            
            preprocessed_text = preprocess_pipeline(
                text,
                remove_stops=remove_stopwords,
                apply_lemmatization=apply_lemmatization
            )
            
            if not preprocessed_text or not preprocessed_text.strip():
                raise DocumentProcessingError(
                    message="Preprocessed text is empty. The document may contain only stopwords or special characters.",
                    details={
                        'original_length': len(text),
                        'preprocessed_length': len(preprocessed_text) if preprocessed_text else 0
                    }
                )
            
            return preprocessed_text
            
        except DocumentProcessingError:
            raise
        except Exception as e:
            raise DocumentProcessingError(
                message=f"Text preprocessing failed: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    def process_document(self, file_path: str, remove_stopwords: bool = True,
                        apply_lemmatization: bool = True) -> Dict[str, any]:
        """
        Complete document processing pipeline: validate, extract, and preprocess.
        
        Args:
            file_path: Path to the document file
            remove_stopwords: Whether to remove stopwords (default: True)
            apply_lemmatization: Whether to apply lemmatization (default: True)
            
        Returns:
            Dictionary containing:
                - raw_text: Original extracted text
                - processed_text: Preprocessed text
                - file_type: Detected file type
                - file_size_mb: File size in megabytes
                - file_path: Path to the file
                
        Raises:
            DocumentProcessingError: If any step fails
        """
        try:
            # Step 1: Validate document
            validation_result = self.validate_document(file_path)
            
            # Step 2: Extract text
            raw_text = self.extract_text(file_path, file_type=validation_result['file_type'])
            
            # Step 3: Preprocess text
            processed_text = self.preprocess_text(
                raw_text,
                remove_stopwords=remove_stopwords,
                apply_lemmatization=apply_lemmatization
            )
            
            return {
                'raw_text': raw_text,
                'processed_text': processed_text,
                'file_type': validation_result['file_type'],
                'file_size_mb': validation_result['file_size_mb'],
                'file_path': file_path,
                'success': True
            }
            
        except DocumentProcessingError:
            raise
        except Exception as e:
            raise DocumentProcessingError(
                message=f"Document processing failed: {str(e)}",
                file_path=file_path,
                details={'error_type': type(e).__name__}
            )
