"""
Database initialization script for SkillMatch AI
"""
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models import DatabaseManager, Base
from config import config
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def init_database(drop_existing=False):
    """
    Initialize the database with all tables
    
    Args:
        drop_existing (bool): If True, drop existing tables before creating new ones
    """
    # Get configuration
    env = os.getenv('FLASK_ENV', 'development')
    app_config = config.get(env, config['default'])
    
    # Create database manager
    db_manager = DatabaseManager(app_config.SQLALCHEMY_DATABASE_URI)
    
    print(f"Initializing database: {app_config.SQLALCHEMY_DATABASE_URI}")
    
    if drop_existing:
        print("Dropping existing tables...")
        db_manager.drop_tables()
        print("Tables dropped successfully.")
    
    print("Creating tables...")
    db_manager.create_tables()
    print("Tables created successfully.")
    
    # Verify tables were created
    print("\nCreated tables:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")
    
    return db_manager


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Initialize SkillMatch AI database')
    parser.add_argument(
        '--drop',
        action='store_true',
        help='Drop existing tables before creating new ones'
    )
    
    args = parser.parse_args()
    
    try:
        init_database(drop_existing=args.drop)
        print("\n✓ Database initialization completed successfully!")
    except Exception as e:
        print(f"\n✗ Error initializing database: {str(e)}")
        sys.exit(1)
