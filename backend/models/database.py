"""
Database models for SkillMatch AI
"""
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Float, Integer, DateTime, 
    ForeignKey, Table, Boolean, create_engine
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import uuid

Base = declarative_base()

def generate_uuid():
    """Generate a UUID string"""
    return str(uuid.uuid4())


# Association tables for many-to-many relationships
resume_skills = Table(
    'resume_skills',
    Base.metadata,
    Column('resume_id', String(36), ForeignKey('resumes.id', ondelete='CASCADE'), primary_key=True),
    Column('skill_id', String(36), ForeignKey('skills.id', ondelete='CASCADE'), primary_key=True),
    Column('relevance_score', Float, default=0.0)
)

job_skills = Table(
    'job_skills',
    Base.metadata,
    Column('job_id', String(36), ForeignKey('job_descriptions.id', ondelete='CASCADE'), primary_key=True),
    Column('skill_id', String(36), ForeignKey('skills.id', ondelete='CASCADE'), primary_key=True),
    Column('importance_score', Float, default=1.0)
)

matched_skills = Table(
    'matched_skills',
    Base.metadata,
    Column('match_id', String(36), ForeignKey('match_results.id', ondelete='CASCADE'), primary_key=True),
    Column('skill_id', String(36), ForeignKey('skills.id', ondelete='CASCADE'), primary_key=True),
    Column('is_matched', Boolean, default=True)
)


class Resume(Base):
    """Resume model representing a candidate's document"""
    __tablename__ = 'resumes'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    candidate_name = Column(String(255), nullable=False, index=True)
    file_path = Column(String(500), nullable=False)
    raw_text = Column(Text)
    processed_text = Column(Text)
    uploaded_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    skills = relationship('Skill', secondary=resume_skills, back_populates='resumes')
    match_results = relationship('MatchResult', back_populates='resume', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Resume(id={self.id}, candidate_name={self.candidate_name})>"


class JobDescription(Base):
    """Job description model representing a job posting"""
    __tablename__ = 'job_descriptions'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255))
    description = Column(Text, nullable=False)
    raw_text = Column(Text)
    processed_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    version = Column(Integer, default=1)
    
    # Relationships
    skills = relationship('Skill', secondary=job_skills, back_populates='jobs')
    match_results = relationship('MatchResult', back_populates='job', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<JobDescription(id={self.id}, title={self.title}, company={self.company})>"


class Skill(Base):
    """Skill model representing a competency or technology"""
    __tablename__ = 'skills'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False, unique=True)
    normalized_name = Column(String(255), nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)
    
    # Relationships
    resumes = relationship('Resume', secondary=resume_skills, back_populates='skills')
    jobs = relationship('JobDescription', secondary=job_skills, back_populates='skills')
    match_results = relationship('MatchResult', secondary=matched_skills, back_populates='matched_skills')
    
    def __repr__(self):
        return f"<Skill(id={self.id}, name={self.name}, category={self.category})>"


class MatchResult(Base):
    """Match result model representing a resume-job match analysis"""
    __tablename__ = 'match_results'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    resume_id = Column(String(36), ForeignKey('resumes.id', ondelete='CASCADE'), nullable=False, index=True)
    job_id = Column(String(36), ForeignKey('job_descriptions.id', ondelete='CASCADE'), nullable=False, index=True)
    match_score = Column(Float, nullable=False, index=True)
    skill_overlap_percentage = Column(Float)
    qualification_level = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    resume = relationship('Resume', back_populates='match_results')
    job = relationship('JobDescription', back_populates='match_results')
    matched_skills = relationship('Skill', secondary=matched_skills, back_populates='match_results')
    
    def __repr__(self):
        return f"<MatchResult(id={self.id}, match_score={self.match_score}, qualification_level={self.qualification_level})>"
    
    def get_qualification_level(self):
        """Calculate qualification level based on match score"""
        if self.match_score >= 80:
            return "Strong Match"
        elif self.match_score >= 60:
            return "Good Match"
        elif self.match_score >= 40:
            return "Moderate Match"
        else:
            return "Weak Match"


# Database session management
class DatabaseManager:
    """Manages database connections and sessions"""
    
    def __init__(self, database_uri):
        self.engine = create_engine(database_uri, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all tables in the database"""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """Drop all tables in the database"""
        Base.metadata.drop_all(bind=self.engine)
    
    def get_session(self):
        """Get a new database session"""
        return self.SessionLocal()
