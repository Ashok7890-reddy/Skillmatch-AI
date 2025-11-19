"""
ResumeRepository for persisting and retrieving resumes from the database.
Provides methods to save, retrieve, list, and delete resumes with their associated skills.
"""

from typing import List, Optional, Dict, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from models.database import Resume as ResumeModel, Skill as SkillModel, resume_skills


class ResumeRepositoryError(Exception):
    """Custom exception for resume repository errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ResumeRepository:
    """
    Repository for managing resumes in the database.
    
    Provides methods to:
    - Create and save resumes
    - Retrieve resumes by ID
    - List all resumes with pagination
    - Delete resumes
    - Manage resume skills associations
    """
    
    def __init__(self, session: Session):
        """
        Initialize the repository with a database session.
        
        Args:
            session: SQLAlchemy database session
        """
        self.session = session
    
    def create(
        self,
        candidate_name: str,
        file_path: str,
        raw_text: str = None,
        processed_text: str = None,
        skills: List[Dict] = None,
        commit: bool = True
    ) -> ResumeModel:
        """
        Create and save a new resume to the database.
        
        Args:
            candidate_name: Name of the candidate
            file_path: Path to the resume file
            raw_text: Raw extracted text from resume (optional)
            processed_text: Preprocessed text (optional)
            skills: List of skill dictionaries with 'name', 'normalized_name', 
                   'category', and optional 'relevance_score' (optional)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            Created ResumeModel database object
            
        Raises:
            ResumeRepositoryError: If creation fails
        """
        try:
            # Create resume model
            resume = ResumeModel(
                candidate_name=candidate_name,
                file_path=file_path,
                raw_text=raw_text,
                processed_text=processed_text,
                uploaded_at=datetime.utcnow()
            )
            
            # Add to session
            self.session.add(resume)
            
            # Flush to get the resume ID before adding skills
            if skills:
                self.session.flush()
                self._add_skills_to_resume(resume, skills)
            
            # Commit if requested
            if commit:
                self.session.commit()
                self.session.refresh(resume)
            
            return resume
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise ResumeRepositoryError(
                f"Failed to create resume: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'candidate_name': candidate_name,
                    'file_path': file_path
                }
            )
    
    def get_by_id(self, resume_id: str) -> Optional[ResumeModel]:
        """
        Retrieve a resume by its ID.
        
        Args:
            resume_id: Resume identifier
            
        Returns:
            ResumeModel object or None if not found
            
        Raises:
            ResumeRepositoryError: If retrieval fails
        """
        try:
            return self.session.query(ResumeModel).filter(
                ResumeModel.id == resume_id
            ).first()
            
        except Exception as e:
            raise ResumeRepositoryError(
                f"Failed to retrieve resume: {str(e)}",
                details={'error_type': type(e).__name__, 'resume_id': resume_id}
            )
    
    def list_all(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        order_by: str = 'uploaded_at',
        order_desc: bool = True
    ) -> Tuple[List[ResumeModel], int]:
        """
        List all resumes with pagination and optional search.
        
        Args:
            page: Page number (1-indexed, default: 1)
            page_size: Number of items per page (default: 20)
            search: Optional search term to filter by candidate name (optional)
            order_by: Field to order by ('uploaded_at' or 'candidate_name', default: 'uploaded_at')
            order_desc: Whether to order descending (default: True)
            
        Returns:
            Tuple of (list of ResumeModel objects, total count)
            
        Raises:
            ResumeRepositoryError: If listing fails
        """
        try:
            query = self.session.query(ResumeModel)
            
            # Apply search filter
            if search:
                search_pattern = f"%{search}%"
                query = query.filter(
                    ResumeModel.candidate_name.ilike(search_pattern)
                )
            
            # Get total count before pagination
            total_count = query.count()
            
            # Apply ordering
            if order_by == 'candidate_name':
                order_field = ResumeModel.candidate_name
            else:  # default to uploaded_at
                order_field = ResumeModel.uploaded_at
            
            if order_desc:
                query = query.order_by(desc(order_field))
            else:
                query = query.order_by(order_field)
            
            # Apply pagination
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
            
            resumes = query.all()
            
            return resumes, total_count
            
        except Exception as e:
            raise ResumeRepositoryError(
                f"Failed to list resumes: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'page': page,
                    'page_size': page_size
                }
            )
    
    def delete(self, resume_id: str, commit: bool = True) -> bool:
        """
        Delete a resume from the database.
        
        This will cascade delete associated match results and skill associations.
        
        Args:
            resume_id: Resume identifier
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            ResumeRepositoryError: If deletion fails
        """
        try:
            resume = self.get_by_id(resume_id)
            
            if not resume:
                return False
            
            self.session.delete(resume)
            
            if commit:
                self.session.commit()
            
            return True
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise ResumeRepositoryError(
                f"Failed to delete resume: {str(e)}",
                details={'error_type': type(e).__name__, 'resume_id': resume_id}
            )
    
    def update(
        self,
        resume_id: str,
        candidate_name: Optional[str] = None,
        raw_text: Optional[str] = None,
        processed_text: Optional[str] = None,
        commit: bool = True
    ) -> Optional[ResumeModel]:
        """
        Update resume fields.
        
        Args:
            resume_id: Resume identifier
            candidate_name: New candidate name (optional)
            raw_text: New raw text (optional)
            processed_text: New processed text (optional)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            Updated ResumeModel or None if not found
            
        Raises:
            ResumeRepositoryError: If update fails
        """
        try:
            resume = self.get_by_id(resume_id)
            
            if not resume:
                return None
            
            # Update fields if provided
            if candidate_name is not None:
                resume.candidate_name = candidate_name
            if raw_text is not None:
                resume.raw_text = raw_text
            if processed_text is not None:
                resume.processed_text = processed_text
            
            if commit:
                self.session.commit()
                self.session.refresh(resume)
            
            return resume
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise ResumeRepositoryError(
                f"Failed to update resume: {str(e)}",
                details={'error_type': type(e).__name__, 'resume_id': resume_id}
            )
    
    def save_resume_skills(
        self,
        resume_id: str,
        skills: List[Dict],
        replace: bool = False,
        commit: bool = True
    ) -> bool:
        """
        Save skills associated with a resume.
        
        Args:
            resume_id: Resume identifier
            skills: List of skill dictionaries with 'name', 'normalized_name', 
                   'category', and optional 'relevance_score'
            replace: If True, replace existing skills; if False, add to existing (default: False)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            True if successful
            
        Raises:
            ResumeRepositoryError: If save fails
        """
        try:
            resume = self.get_by_id(resume_id)
            
            if not resume:
                raise ResumeRepositoryError(
                    f"Resume not found",
                    details={'resume_id': resume_id}
                )
            
            # Clear existing skills if replace is True
            if replace:
                resume.skills.clear()
                self.session.flush()
            
            # Add new skills
            self._add_skills_to_resume(resume, skills)
            
            if commit:
                self.session.commit()
            
            return True
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise ResumeRepositoryError(
                f"Failed to save resume skills: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'resume_id': resume_id,
                    'skill_count': len(skills) if skills else 0
                }
            )
    
    def get_resume_skills(self, resume_id: str) -> List[Dict]:
        """
        Retrieve all skills associated with a resume.
        
        Args:
            resume_id: Resume identifier
            
        Returns:
            List of skill dictionaries with 'id', 'name', 'normalized_name', 
            'category', and 'relevance_score'
            
        Raises:
            ResumeRepositoryError: If retrieval fails
        """
        try:
            resume = self.get_by_id(resume_id)
            
            if not resume:
                return []
            
            # Query to get skills with relevance scores from association table
            result = self.session.query(
                SkillModel,
                resume_skills.c.relevance_score
            ).join(
                resume_skills,
                SkillModel.id == resume_skills.c.skill_id
            ).filter(
                resume_skills.c.resume_id == resume_id
            ).all()
            
            return [
                {
                    'id': skill.id,
                    'name': skill.name,
                    'normalized_name': skill.normalized_name,
                    'category': skill.category,
                    'relevance_score': relevance_score or 0.0
                }
                for skill, relevance_score in result
            ]
            
        except Exception as e:
            raise ResumeRepositoryError(
                f"Failed to retrieve resume skills: {str(e)}",
                details={'error_type': type(e).__name__, 'resume_id': resume_id}
            )
    
    def _add_skills_to_resume(self, resume: ResumeModel, skills: List[Dict]) -> None:
        """
        Internal method to add skills to a resume.
        
        Args:
            resume: ResumeModel object
            skills: List of skill dictionaries
        """
        for skill_data in skills:
            # Get or create skill
            skill = self._get_or_create_skill(
                name=skill_data['name'],
                normalized_name=skill_data['normalized_name'],
                category=skill_data['category']
            )
            
            # Add to resume if not already present
            if skill not in resume.skills:
                resume.skills.append(skill)
                
                # Set relevance score if provided
                relevance_score = skill_data.get('relevance_score', 0.0)
                if relevance_score > 0:
                    # Update the association table with relevance score
                    self.session.execute(
                        resume_skills.update().where(
                            (resume_skills.c.resume_id == resume.id) &
                            (resume_skills.c.skill_id == skill.id)
                        ).values(relevance_score=relevance_score)
                    )
    
    def _get_or_create_skill(
        self,
        name: str,
        normalized_name: str,
        category: str
    ) -> SkillModel:
        """
        Get existing skill from database or create new one.
        
        Args:
            name: Skill name
            normalized_name: Normalized skill name
            category: Skill category
            
        Returns:
            SkillModel database object
        """
        # Try to find existing skill by normalized name
        skill = self.session.query(SkillModel).filter(
            SkillModel.normalized_name == normalized_name
        ).first()
        
        if skill:
            return skill
        
        # Create new skill
        skill = SkillModel(
            name=name,
            normalized_name=normalized_name,
            category=category
        )
        
        self.session.add(skill)
        self.session.flush()  # Get the skill ID
        
        return skill
    
    def count(self, search: Optional[str] = None) -> int:
        """
        Count total number of resumes.
        
        Args:
            search: Optional search term to filter by candidate name
            
        Returns:
            Total count of resumes
        """
        try:
            query = self.session.query(ResumeModel)
            
            if search:
                search_pattern = f"%{search}%"
                query = query.filter(
                    ResumeModel.candidate_name.ilike(search_pattern)
                )
            
            return query.count()
            
        except Exception as e:
            raise ResumeRepositoryError(
                f"Failed to count resumes: {str(e)}",
                details={'error_type': type(e).__name__}
            )
