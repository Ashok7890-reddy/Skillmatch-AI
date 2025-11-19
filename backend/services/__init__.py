"""
Services module for SkillMatch AI.
Contains document processing, text extraction, preprocessing, embedding generation, and similarity calculation services.
"""

from .document_processor import DocumentProcessor, DocumentProcessingError
from .text_extraction import (
    extract_text_from_pdf,
    extract_text_from_txt,
    extract_text_from_docx,
    detect_file_type,
    validate_file,
    TextExtractionError
)
from .text_preprocessing import (
    tokenize,
    remove_stopwords,
    lemmatize,
    clean_text,
    preprocess_pipeline,
    preprocess_pipeline_tokens
)
from .skill_extractor import SkillExtractor, ExtractedSkill
from .skill_extraction import SkillExtractionError
from .embedding_generator import EmbeddingGenerator, EmbeddingGenerationError
from .similarity_calculator import SimilarityCalculator, SimilarityCalculationError
from .matching_engine import MatchingEngine, MatchResult, MatchingEngineError
from .analytics_engine import AnalyticsEngine, AnalyticsEngineError
from .data_aggregation import (
    calculate_skill_frequency,
    filter_by_date_range,
    calculate_statistics,
    calculate_percentiles,
    group_by_time_period,
    aggregate_by_category,
    calculate_distribution,
    calculate_growth_rate,
    calculate_moving_average,
    normalize_values,
    get_date_range_presets,
    DataAggregationError
)
from .export_service import ExportService, ExportServiceError
from .report_formatter import ReportFormatter, ReportFormatterError

__all__ = [
    'DocumentProcessor',
    'DocumentProcessingError',
    'extract_text_from_pdf',
    'extract_text_from_txt',
    'extract_text_from_docx',
    'detect_file_type',
    'validate_file',
    'TextExtractionError',
    'tokenize',
    'remove_stopwords',
    'lemmatize',
    'clean_text',
    'preprocess_pipeline',
    'preprocess_pipeline_tokens',
    'SkillExtractor',
    'ExtractedSkill',
    'SkillExtractionError',
    'EmbeddingGenerator',
    'EmbeddingGenerationError',
    'SimilarityCalculator',
    'SimilarityCalculationError',
    'MatchingEngine',
    'MatchResult',
    'MatchingEngineError',
    'AnalyticsEngine',
    'AnalyticsEngineError',
    'calculate_skill_frequency',
    'filter_by_date_range',
    'calculate_statistics',
    'calculate_percentiles',
    'group_by_time_period',
    'aggregate_by_category',
    'calculate_distribution',
    'calculate_growth_rate',
    'calculate_moving_average',
    'normalize_values',
    'get_date_range_presets',
    'DataAggregationError',
    'ExportService',
    'ExportServiceError',
    'ReportFormatter',
    'ReportFormatterError'
]
