"""
Text extraction module for processing multiple file formats.
Supports PDF, TXT, and DOCX file formats.
"""

import os
from typing import Optional
import PyPDF2
import pdfplumber
from docx import Document


class TextExtractionError(Exception):
    """Custom exception for text extraction errors."""
    def __init__(self, message: str, file_path: str = None, details: dict = None):
        self.message = message
        self.file_path = file_path
        self.details = details or {}
        super().__init__(self.message)


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF files using pdfplumber with PyPDF2 fallback.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text as string
        
    Raises:
        TextExtractionError: If extraction fails
    """
    if not os.path.exists(file_path):
        raise TextExtractionError(
            f"File not found: {file_path}",
            file_path=file_path
        )
    
    try:
        # Try pdfplumber first (better text extraction)
        with pdfplumber.open(file_path) as pdf:
            text_parts = []
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            
            text = "\n".join(text_parts)
            
            if text.strip():
                return text
            
            # If pdfplumber returns empty, try PyPDF2
            raise Exception("pdfplumber returned empty text")
            
    except Exception as e:
        # Fallback to PyPDF2
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_parts = []
                
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                text = "\n".join(text_parts)
                
                if not text.strip():
                    raise TextExtractionError(
                        "PDF file appears to be empty or contains only images",
                        file_path=file_path,
                        details={"pages": len(pdf_reader.pages)}
                    )
                
                return text
                
        except PyPDF2.errors.PdfReadError as pdf_error:
            raise TextExtractionError(
                f"Failed to read PDF file: {str(pdf_error)}",
                file_path=file_path,
                details={"error_type": "PdfReadError"}
            )
        except Exception as fallback_error:
            raise TextExtractionError(
                f"Failed to extract text from PDF: {str(fallback_error)}",
                file_path=file_path,
                details={"primary_error": str(e), "fallback_error": str(fallback_error)}
            )


def extract_text_from_txt(file_path: str) -> str:
    """
    Extract text from TXT files.
    
    Args:
        file_path: Path to the TXT file
        
    Returns:
        Extracted text as string
        
    Raises:
        TextExtractionError: If extraction fails
    """
    if not os.path.exists(file_path):
        raise TextExtractionError(
            f"File not found: {file_path}",
            file_path=file_path
        )
    
    try:
        # Try UTF-8 first
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
            return text
            
    except UnicodeDecodeError:
        # Fallback to latin-1 encoding
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
                return text
        except Exception as e:
            raise TextExtractionError(
                f"Failed to read TXT file with multiple encodings: {str(e)}",
                file_path=file_path,
                details={"error_type": "EncodingError"}
            )
    except Exception as e:
        raise TextExtractionError(
            f"Failed to extract text from TXT file: {str(e)}",
            file_path=file_path
        )


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from DOCX files using python-docx.
    
    Args:
        file_path: Path to the DOCX file
        
    Returns:
        Extracted text as string
        
    Raises:
        TextExtractionError: If extraction fails
    """
    if not os.path.exists(file_path):
        raise TextExtractionError(
            f"File not found: {file_path}",
            file_path=file_path
        )
    
    try:
        doc = Document(file_path)
        text_parts = []
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)
        
        text = "\n".join(text_parts)
        
        if not text.strip():
            raise TextExtractionError(
                "DOCX file appears to be empty",
                file_path=file_path,
                details={"paragraphs": len(doc.paragraphs), "tables": len(doc.tables)}
            )
        
        return text
        
    except Exception as e:
        if isinstance(e, TextExtractionError):
            raise
        raise TextExtractionError(
            f"Failed to extract text from DOCX file: {str(e)}",
            file_path=file_path,
            details={"error_type": type(e).__name__}
        )


def detect_file_type(file_path: str) -> str:
    """
    Detect file type based on file extension.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File type as lowercase string ('pdf', 'txt', 'docx')
        
    Raises:
        TextExtractionError: If file type is unsupported
    """
    if not os.path.exists(file_path):
        raise TextExtractionError(
            f"File not found: {file_path}",
            file_path=file_path
        )
    
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    supported_formats = {
        '.pdf': 'pdf',
        '.txt': 'txt',
        '.docx': 'docx'
    }
    
    if ext not in supported_formats:
        raise TextExtractionError(
            f"Unsupported file format: {ext}",
            file_path=file_path,
            details={
                "uploaded_format": ext,
                "supported_formats": list(supported_formats.keys())
            }
        )
    
    return supported_formats[ext]


def validate_file(file_path: str, max_size_mb: int = 10) -> bool:
    """
    Validate file existence, type, and size.
    
    Args:
        file_path: Path to the file
        max_size_mb: Maximum file size in megabytes (default: 10MB)
        
    Returns:
        True if file is valid
        
    Raises:
        TextExtractionError: If validation fails
    """
    if not os.path.exists(file_path):
        raise TextExtractionError(
            f"File not found: {file_path}",
            file_path=file_path
        )
    
    # Check file type
    detect_file_type(file_path)
    
    # Check file size
    file_size_bytes = os.path.getsize(file_path)
    file_size_mb = file_size_bytes / (1024 * 1024)
    
    if file_size_mb > max_size_mb:
        raise TextExtractionError(
            f"File size exceeds maximum allowed size of {max_size_mb}MB",
            file_path=file_path,
            details={
                "file_size_mb": round(file_size_mb, 2),
                "max_size_mb": max_size_mb
            }
        )
    
    return True
