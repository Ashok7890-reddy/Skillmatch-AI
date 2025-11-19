# Document Processing Service

This module provides comprehensive document processing capabilities for the SkillMatch AI system, including text extraction from multiple file formats and NLP-based text preprocessing.

## Features

### Text Extraction
- **PDF Files**: Extracts text using pdfplumber with PyPDF2 fallback
- **TXT Files**: Handles UTF-8 and Latin-1 encodings
- **DOCX Files**: Extracts text from paragraphs and tables

### Text Preprocessing
- **Tokenization**: Using spaCy NLP model
- **Stopword Removal**: Removes common English stopwords
- **Lemmatization**: Reduces words to their base form
- **Text Cleaning**: Removes URLs, emails, special characters, and normalizes whitespace

### Validation
- File format validation (PDF, TXT, DOCX)
- File size validation (configurable, default 10MB)
- File existence checks

## Usage

### Basic Document Processing

```python
from services import DocumentProcessor

# Initialize processor
processor = DocumentProcessor(max_file_size_mb=10)

# Process a document (full pipeline)
result = processor.process_document('path/to/resume.pdf')

print(f"Raw text: {result['raw_text']}")
print(f"Processed text: {result['processed_text']}")
print(f"File type: {result['file_type']}")
```

### Individual Operations

```python
from services import DocumentProcessor

processor = DocumentProcessor()

# Validate document
validation = processor.validate_document('resume.pdf')

# Extract text only
raw_text = processor.extract_text('resume.pdf')

# Preprocess text only
processed_text = processor.preprocess_text(raw_text)
```

### Text Extraction Functions

```python
from services import (
    extract_text_from_pdf,
    extract_text_from_txt,
    extract_text_from_docx
)

# Extract from specific format
pdf_text = extract_text_from_pdf('document.pdf')
txt_text = extract_text_from_txt('document.txt')
docx_text = extract_text_from_docx('document.docx')
```

### Text Preprocessing Functions

```python
from services import (
    tokenize,
    remove_stopwords,
    lemmatize,
    clean_text,
    preprocess_pipeline
)

# Individual preprocessing steps
tokens = tokenize("This is sample text")
filtered = remove_stopwords(tokens)
lemmatized = lemmatize(filtered)

# Or use the complete pipeline
processed = preprocess_pipeline(
    "This is sample text",
    remove_stops=True,
    apply_lemmatization=True
)
```

## Error Handling

All functions raise `DocumentProcessingError` or `TextExtractionError` with detailed error messages:

```python
from services import DocumentProcessor, DocumentProcessingError

processor = DocumentProcessor()

try:
    result = processor.process_document('invalid.xlsx')
except DocumentProcessingError as e:
    print(f"Error: {e.message}")
    print(f"Details: {e.details}")
    print(f"File: {e.file_path}")
```

## Requirements

- PyPDF2 >= 3.0.1
- pdfplumber >= 0.10.3
- python-docx >= 1.1.0
- spacy >= 3.7.2
- nltk >= 3.8.1

### spaCy Model

The preprocessing module requires the spaCy English model:

```bash
python -m spacy download en_core_web_sm
```

## Testing

Run the test suite:

```bash
python test_document_processing.py
```

## Module Structure

```
services/
├── __init__.py                  # Module exports
├── text_extraction.py           # Text extraction from files
├── text_preprocessing.py        # NLP preprocessing pipeline
├── document_processor.py        # Main DocumentProcessor class
└── README.md                    # This file
```

## API Reference

### DocumentProcessor Class

#### `__init__(max_file_size_mb: int = 10)`
Initialize the document processor with optional file size limit.

#### `validate_document(file_path: str) -> Dict`
Validate file format and size. Returns validation results.

#### `extract_text(file_path: str, file_type: Optional[str] = None) -> str`
Extract text from document. Auto-detects file type if not provided.

#### `preprocess_text(text: str, remove_stopwords: bool = True, apply_lemmatization: bool = True) -> str`
Preprocess text using NLP pipeline.

#### `process_document(file_path: str, remove_stopwords: bool = True, apply_lemmatization: bool = True) -> Dict`
Complete pipeline: validate, extract, and preprocess. Returns dictionary with raw_text, processed_text, and metadata.

### Exception Classes

#### `TextExtractionError`
Raised when text extraction fails.

#### `DocumentProcessingError`
Raised when document processing fails.

Both exceptions include:
- `message`: Error description
- `file_path`: Path to the file (if applicable)
- `details`: Additional error details as dictionary
