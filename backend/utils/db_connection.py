"""
Database connection utilities for SkillMatch AI
"""
import os
from contextlib import contextmanager
from models import DatabaseManager
from config import config
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Global database manager instance
_db_manager = None


def get_db_manager():
    """
    Get or create the global database manager instance
    
    Returns:
        DatabaseManager: The database manager instance
    """
    global _db_manager
    
    if _db_manager is None:
        env = os.getenv('FLASK_ENV', 'development')
        app_config = config.get(env, config['default'])
        _db_manager = DatabaseManager(app_config.SQLALCHEMY_DATABASE_URI)
    
    return _db_manager


@contextmanager
def get_db_session():
    """
    Context manager for database sessions
    
    Usage:
        with get_db_session() as session:
            # Use session here
            pass
    
    Yields:
        Session: SQLAlchemy session
    """
    db_manager = get_db_manager()
    session = db_manager.get_session()
    
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """Initialize database tables"""
    db_manager = get_db_manager()
    db_manager.create_tables()


def reset_db():
    """Drop and recreate all database tables"""
    db_manager = get_db_manager()
    db_manager.drop_tables()
    db_manager.create_tables()
