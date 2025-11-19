"""
Database seed script for SkillMatch AI
Populates the database with sample skills for testing
"""
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models import DatabaseManager, Skill
from config import config
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Sample skills data organized by category
SAMPLE_SKILLS = [
    # Technical Skills - Programming Languages
    {'name': 'Python', 'category': 'technical'},
    {'name': 'JavaScript', 'category': 'technical'},
    {'name': 'Java', 'category': 'technical'},
    {'name': 'C++', 'category': 'technical'},
    {'name': 'TypeScript', 'category': 'technical'},
    {'name': 'Go', 'category': 'technical'},
    {'name': 'Rust', 'category': 'technical'},
    {'name': 'Ruby', 'category': 'technical'},
    {'name': 'PHP', 'category': 'technical'},
    {'name': 'C#', 'category': 'technical'},
    
    # Technical Skills - Frameworks & Libraries
    {'name': 'React', 'category': 'technical'},
    {'name': 'Angular', 'category': 'technical'},
    {'name': 'Vue.js', 'category': 'technical'},
    {'name': 'Django', 'category': 'technical'},
    {'name': 'Flask', 'category': 'technical'},
    {'name': 'FastAPI', 'category': 'technical'},
    {'name': 'Node.js', 'category': 'technical'},
    {'name': 'Express.js', 'category': 'technical'},
    {'name': 'Spring Boot', 'category': 'technical'},
    {'name': 'TensorFlow', 'category': 'technical'},
    {'name': 'PyTorch', 'category': 'technical'},
    {'name': 'scikit-learn', 'category': 'technical'},
    
    # Technical Skills - Databases
    {'name': 'SQL', 'category': 'technical'},
    {'name': 'PostgreSQL', 'category': 'technical'},
    {'name': 'MySQL', 'category': 'technical'},
    {'name': 'MongoDB', 'category': 'technical'},
    {'name': 'Redis', 'category': 'technical'},
    {'name': 'Elasticsearch', 'category': 'technical'},
    
    # Technical Skills - Cloud & DevOps
    {'name': 'AWS', 'category': 'technical'},
    {'name': 'Azure', 'category': 'technical'},
    {'name': 'Google Cloud Platform', 'category': 'technical'},
    {'name': 'Docker', 'category': 'technical'},
    {'name': 'Kubernetes', 'category': 'technical'},
    {'name': 'CI/CD', 'category': 'technical'},
    {'name': 'Jenkins', 'category': 'technical'},
    {'name': 'Git', 'category': 'technical'},
    {'name': 'GitHub Actions', 'category': 'technical'},
    
    # Technical Skills - Data & ML
    {'name': 'Machine Learning', 'category': 'technical'},
    {'name': 'Deep Learning', 'category': 'technical'},
    {'name': 'Natural Language Processing', 'category': 'technical'},
    {'name': 'Computer Vision', 'category': 'technical'},
    {'name': 'Data Analysis', 'category': 'technical'},
    {'name': 'Data Visualization', 'category': 'technical'},
    {'name': 'Big Data', 'category': 'technical'},
    {'name': 'Apache Spark', 'category': 'technical'},
    
    # Tools
    {'name': 'VS Code', 'category': 'tool'},
    {'name': 'IntelliJ IDEA', 'category': 'tool'},
    {'name': 'Jupyter Notebook', 'category': 'tool'},
    {'name': 'Postman', 'category': 'tool'},
    {'name': 'Jira', 'category': 'tool'},
    {'name': 'Confluence', 'category': 'tool'},
    
    # Soft Skills
    {'name': 'Communication', 'category': 'soft_skill'},
    {'name': 'Leadership', 'category': 'soft_skill'},
    {'name': 'Team Collaboration', 'category': 'soft_skill'},
    {'name': 'Problem Solving', 'category': 'soft_skill'},
    {'name': 'Critical Thinking', 'category': 'soft_skill'},
    {'name': 'Time Management', 'category': 'soft_skill'},
    {'name': 'Adaptability', 'category': 'soft_skill'},
    {'name': 'Project Management', 'category': 'soft_skill'},
    {'name': 'Agile Methodology', 'category': 'soft_skill'},
    {'name': 'Scrum', 'category': 'soft_skill'},
    
    # Certifications
    {'name': 'AWS Certified Solutions Architect', 'category': 'certification'},
    {'name': 'PMP', 'category': 'certification'},
    {'name': 'Certified Kubernetes Administrator', 'category': 'certification'},
    {'name': 'Google Cloud Professional', 'category': 'certification'},
    {'name': 'Microsoft Azure Certified', 'category': 'certification'},
]


def seed_skills(db_manager):
    """
    Seed the database with sample skills
    
    Args:
        db_manager: DatabaseManager instance
    """
    session = db_manager.get_session()
    
    try:
        print("Seeding skills...")
        added_count = 0
        skipped_count = 0
        
        for skill_data in SAMPLE_SKILLS:
            # Check if skill already exists
            existing_skill = session.query(Skill).filter_by(name=skill_data['name']).first()
            
            if existing_skill:
                skipped_count += 1
                continue
            
            # Create new skill
            skill = Skill(
                name=skill_data['name'],
                normalized_name=skill_data['name'].lower().strip(),
                category=skill_data['category']
            )
            session.add(skill)
            added_count += 1
        
        session.commit()
        
        print(f"✓ Added {added_count} skills")
        if skipped_count > 0:
            print(f"  Skipped {skipped_count} existing skills")
        
        # Display summary by category
        print("\nSkills by category:")
        categories = session.query(Skill.category, 
                                   session.query(Skill).filter_by(category=Skill.category).count()
                                   ).distinct().all()
        
        for category in ['technical', 'tool', 'soft_skill', 'certification']:
            count = session.query(Skill).filter_by(category=category).count()
            print(f"  - {category}: {count} skills")
        
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def main():
    """Main function to seed the database"""
    # Get configuration
    env = os.getenv('FLASK_ENV', 'development')
    app_config = config.get(env, config['default'])
    
    # Create database manager
    db_manager = DatabaseManager(app_config.SQLALCHEMY_DATABASE_URI)
    
    print(f"Seeding database: {app_config.SQLALCHEMY_DATABASE_URI}")
    
    try:
        seed_skills(db_manager)
        print("\n✓ Database seeding completed successfully!")
    except Exception as e:
        print(f"\n✗ Error seeding database: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
