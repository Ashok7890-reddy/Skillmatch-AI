"""
Configuration settings for SkillMatch AI
"""
import os
from pathlib import Path
from typing import Optional
import logging

BASE_DIR = Path(__file__).parent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when configuration validation fails"""
    pass


class Config:
    """Base configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB default
    
    # File upload settings
    UPLOAD_FOLDER = Path(os.getenv('UPLOAD_FOLDER', str(BASE_DIR / 'uploads')))
    ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 16 * 1024 * 1024))  # 16MB
    
    # Database settings
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        f'sqlite:///{BASE_DIR / "skillmatch.db"}'
    )
    SQLALCHEMY_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 10))
    SQLALCHEMY_POOL_TIMEOUT = int(os.getenv('DB_POOL_TIMEOUT', 30))
    SQLALCHEMY_POOL_RECYCLE = int(os.getenv('DB_POOL_RECYCLE', 3600))
    
    # NLP Model settings
    SPACY_MODEL = os.getenv('SPACY_MODEL', 'en_core_web_sm')
    SENTENCE_TRANSFORMER_MODEL = os.getenv('SENTENCE_TRANSFORMER_MODEL', 'all-MiniLM-L6-v2')
    NLP_BATCH_SIZE = int(os.getenv('NLP_BATCH_SIZE', 32))
    
    # Cache settings
    CACHE_TYPE = os.getenv('CACHE_TYPE', 'simple')
    CACHE_DEFAULT_TIMEOUT = int(os.getenv('CACHE_DEFAULT_TIMEOUT', 300))
    REDIS_URL = os.getenv('REDIS_URL', None)
    
    # Matching engine settings
    STRONG_MATCH_THRESHOLD = int(os.getenv('STRONG_MATCH_THRESHOLD', 80))
    GOOD_MATCH_THRESHOLD = int(os.getenv('GOOD_MATCH_THRESHOLD', 60))
    MODERATE_MATCH_THRESHOLD = int(os.getenv('MODERATE_MATCH_THRESHOLD', 40))
    MATCHING_TIMEOUT = int(os.getenv('MATCHING_TIMEOUT', 60))  # seconds
    MAX_BATCH_SIZE = int(os.getenv('MAX_BATCH_SIZE', 50))
    
    # Processing settings
    ENABLE_PARALLEL_PROCESSING = os.getenv('ENABLE_PARALLEL_PROCESSING', 'true').lower() == 'true'
    MAX_WORKERS = int(os.getenv('MAX_WORKERS', 4))
    
    # API settings
    API_RATE_LIMIT = os.getenv('API_RATE_LIMIT', '100 per hour')
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    # Logging settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', None)
    
    # Export settings
    EXPORT_FOLDER = Path(os.getenv('EXPORT_FOLDER', str(BASE_DIR / 'exports')))
    EXPORT_RETENTION_DAYS = int(os.getenv('EXPORT_RETENTION_DAYS', 7))
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate configuration settings
        Returns True if valid, raises ConfigurationError otherwise
        """
        errors = []
        
        # Validate required directories exist or can be created
        for folder_attr in ['UPLOAD_FOLDER', 'EXPORT_FOLDER']:
            folder = getattr(cls, folder_attr)
            try:
                folder.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                errors.append(f"Cannot create {folder_attr} at {folder}: {e}")
        
        # Validate thresholds
        if not (0 <= cls.MODERATE_MATCH_THRESHOLD < cls.GOOD_MATCH_THRESHOLD < cls.STRONG_MATCH_THRESHOLD <= 100):
            errors.append(
                f"Invalid match thresholds: MODERATE({cls.MODERATE_MATCH_THRESHOLD}) < "
                f"GOOD({cls.GOOD_MATCH_THRESHOLD}) < STRONG({cls.STRONG_MATCH_THRESHOLD})"
            )
        
        # Validate file size limits
        if cls.MAX_FILE_SIZE <= 0:
            errors.append(f"MAX_FILE_SIZE must be positive, got {cls.MAX_FILE_SIZE}")
        
        # Validate batch size
        if cls.MAX_BATCH_SIZE <= 0:
            errors.append(f"MAX_BATCH_SIZE must be positive, got {cls.MAX_BATCH_SIZE}")
        
        # Validate timeout
        if cls.MATCHING_TIMEOUT <= 0:
            errors.append(f"MATCHING_TIMEOUT must be positive, got {cls.MATCHING_TIMEOUT}")
        
        # Validate worker count
        if cls.MAX_WORKERS <= 0:
            errors.append(f"MAX_WORKERS must be positive, got {cls.MAX_WORKERS}")
        
        if errors:
            error_msg = "Configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            raise ConfigurationError(error_msg)
        
        logger.info("Configuration validation passed")
        return True
    
    @classmethod
    def init_app(cls, app):
        """Initialize application with configuration"""
        # Create necessary directories
        cls.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        cls.EXPORT_FOLDER.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        log_level = getattr(logging, cls.LOG_LEVEL.upper(), logging.INFO)
        logging.getLogger().setLevel(log_level)
        
        if cls.LOG_FILE:
            file_handler = logging.FileHandler(cls.LOG_FILE)
            file_handler.setLevel(log_level)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(formatter)
            logging.getLogger().addHandler(file_handler)
        
        logger.info(f"Application initialized with {cls.__name__}")


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    
    # More verbose logging in development
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'DEBUG')
    
    # Disable some production features
    SQLALCHEMY_ECHO = True  # Log SQL queries
    
    @classmethod
    def init_app(cls, app):
        super().init_app(app)
        logger.info("Running in DEVELOPMENT mode")


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    # Stricter settings for production
    SQLALCHEMY_ECHO = False
    
    @classmethod
    def validate(cls) -> bool:
        """Additional validation for production"""
        errors = []
        
        # Run base validation
        try:
            super().validate()
        except ConfigurationError as e:
            errors.append(str(e))
        
        # Production-specific validations
        if cls.SECRET_KEY == 'dev-secret-key-change-in-production':
            errors.append("SECRET_KEY must be changed in production")
        
        if 'sqlite' in cls.SQLALCHEMY_DATABASE_URI.lower():
            logger.warning("Using SQLite in production is not recommended")
        
        if cls.DEBUG:
            errors.append("DEBUG must be False in production")
        
        if errors:
            error_msg = "Production configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            raise ConfigurationError(error_msg)
        
        return True
    
    @classmethod
    def init_app(cls, app):
        super().init_app(app)
        logger.info("Running in PRODUCTION mode")
        
        # Validate production config
        cls.validate()


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    
    # Use in-memory database for tests
    SQLALCHEMY_DATABASE_URI = os.getenv('TEST_DATABASE_URL', 'sqlite:///:memory:')
    
    # Disable some features for faster tests
    SQLALCHEMY_ECHO = False
    ENABLE_PARALLEL_PROCESSING = False
    
    # Use smaller limits for tests
    MAX_BATCH_SIZE = 10
    MATCHING_TIMEOUT = 10
    
    @classmethod
    def init_app(cls, app):
        super().init_app(app)
        logger.info("Running in TESTING mode")


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name: Optional[str] = None) -> Config:
    """
    Get configuration object based on environment
    
    Args:
        config_name: Configuration name ('development', 'production', 'testing')
                    If None, uses FLASK_ENV environment variable
    
    Returns:
        Configuration class
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    config_class = config.get(config_name, config['default'])
    
    # Validate configuration
    try:
        config_class.validate()
    except ConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        raise
    
    return config_class
