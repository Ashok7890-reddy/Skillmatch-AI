"""
JobRepository for persisting and retrieving job descriptions from the database.
Provides methods to save, retrieve, update, list, and delete job descriptions with version tracking.
"""

from typing import List, Optional, Dict, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from models.database import JobDescription as JobModel, Skill as SkillModel, job_skills


class JobRepositoryError(Exception):
    """Custom exception for job repository errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class JobRepository:
    """
    Repository for managing job descriptions in the database.
    
    Provides methods to:
    - Create and save job descriptions
    - Retrieve jobs by ID
    - Update jobs with version tracking
    - List jobs with filtering
    - Delete jobs
    - Manage job required skills
    """
    
    def __init__(self, session: Session):
        """
        Initialize the repository with a database session.
        
        Args:
            session: SQLAlchemy database session
        """
        self.session = session
    
    def create_job(
        self,
        title: str,
        description: str,
        company: Optional[str] = None,
        raw_text: Optional[str] = None,
        processed_text: Optional[str] = None,
        required_skills: List[Dict] = None,
        commit: bool = True
    ) -> JobModel:
        """
        Create and save a new job description to the database.
        
        Args:
            title: Job title
            description: Job description text
            company: Company name (optional)
            raw_text: Raw text from job posting (optional)
            processed_text: Preprocessed text (optional)
            required_skills: List of skill dictionaries with 'name', 'normalized_name',
                           'category', and optional 'importance_score' (optional)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            Created JobModel database object
            
        Raises:
            JobRepositoryError: If creation fails
        """
        try:
            # Create job model
            job = JobModel(
                title=title,
                description=description,
                company=company,
                raw_text=raw_text,
                processed_text=processed_text,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                version=1
            )
            
            # Add to session
            self.session.add(job)
            
            # Flush to get the job ID before adding skills
            if required_skills:
                self.session.flush()
                self._add_skills_to_job(job, required_skills)
            
            # Commit if requested
            if commit:
                self.session.commit()
                self.session.refresh(job)
            
            return job
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise JobRepositoryError(
                f"Failed to create job: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'title': title,
                    'company': company
                }
            )
    
    def get_job(self, job_id: str) -> Optional[JobModel]:
        """
        Retrieve a job description by its ID.
        
        Args:
            job_id: Job identifier
            
        Returns:
            JobModel object or None if not found
            
        Raises:
            JobRepositoryError: If retrieval fails
        """
        try:
            return self.session.query(JobModel).filter(
                JobModel.id == job_id
            ).first()
            
        except Exception as e:
            raise JobRepositoryError(
                f"Failed to retrieve job: {str(e)}",
                details={'error_type': type(e).__name__, 'job_id': job_id}
            )
    
    def update_job(
        self,
        job_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        company: Optional[str] = None,
        raw_text: Optional[str] = None,
        processed_text: Optional[str] = None,
        required_skills: Optional[List[Dict]] = None,
        increment_version: bool = True,
        commit: bool = True
    ) -> Optional[JobModel]:
        """
        Update a job description with version tracking.
        
        Args:
            job_id: Job identifier
            title: New job title (optional)
            description: New job description (optional)
            company: New company name (optional)
            raw_text: New raw text (optional)
            processed_text: New processed text (optional)
            required_skills: New list of required skills (optional)
            increment_version: Whether to increment version number (default: True)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            Updated JobModel or None if not found
            
        Raises:
            JobRepositoryError: If update fails
        """
        try:
            job = self.get_job(job_id)
            
            if not job:
                return None
            
            # Update fields if provided
            if title is not None:
                job.title = title
            if description is not None:
                job.description = description
            if company is not None:
                job.company = company
            if raw_text is not None:
                job.raw_text = raw_text
            if processed_text is not None:
                job.processed_text = processed_text
            
            # Update timestamp
            job.updated_at = datetime.utcnow()
            
            # Increment version if requested
            if increment_version:
                job.version += 1
            
            # Update skills if provided
            if required_skills is not None:
                job.skills.clear()
                self.session.flush()
                self._add_skills_to_job(job, required_skills)
            
            if commit:
                self.session.commit()
                self.session.refresh(job)
            
            return job
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise JobRepositoryError(
                f"Failed to update job: {str(e)}",
                details={'error_type': type(e).__name__, 'job_id': job_id}
            )
    
    def delete_job(self, job_id: str, commit: bool = True) -> bool:
        """
        Delete a job description from the database.
        
        This will cascade delete associated match results and skill associations.
        
        Args:
            job_id: Job identifier
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            JobRepositoryError: If deletion fails
        """
        try:
            job = self.get_job(job_id)
            
            if not job:
                return False
            
            self.session.delete(job)
            
            if commit:
                self.session.commit()
            
            return True
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise JobRepositoryError(
                f"Failed to delete job: {str(e)}",
                details={'error_type': type(e).__name__, 'job_id': job_id}
            )
    
    def list_jobs(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        company: Optional[str] = None,
        order_by: str = 'created_at',
        order_desc: bool = True
    ) -> Tuple[List[JobModel], int]:
        """
        List job descriptions with filtering and pagination.
        
        Args:
            page: Page number (1-indexed, default: 1)
            page_size: Number of items per page (default: 20)
            search: Optional search term to filter by title or description (optional)
            company: Filter by company name (optional)
            order_by: Field to order by ('created_at', 'updated_at', or 'title', default: 'created_at')
            order_desc: Whether to order descending (default: True)
            
        Returns:
            Tuple of (list of JobModel objects, total count)
            
        Raises:
            JobRepositoryError: If listing fails
        """
        try:
            query = self.session.query(JobModel)
            
            # Apply filters
            filters = []
            
            if search:
                search_pattern = f"%{search}%"
                filters.append(
                    or_(
                        JobModel.title.ilike(search_pattern),
                        JobModel.description.ilike(search_pattern)
                    )
                )
            
            if company:
                filters.append(JobModel.company.ilike(f"%{company}%"))
            
            if filters:
                query = query.filter(*filters)
            
            # Get total count before pagination
            total_count = query.count()
            
            # Apply ordering
            if order_by == 'title':
                order_field = JobModel.title
            elif order_by == 'updated_at':
                order_field = JobModel.updated_at
            else:  # default to created_at
                order_field = JobModel.created_at
            
            if order_desc:
                query = query.order_by(desc(order_field))
            else:
                query = query.order_by(order_field)
            
            # Apply pagination
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)
            
            jobs = query.all()
            
            return jobs, total_count
            
        except Exception as e:
            raise JobRepositoryError(
                f"Failed to list jobs: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'page': page,
                    'page_size': page_size
                }
            )
    
    def save_job_skills(
        self,
        job_id: str,
        skills: List[Dict],
        replace: bool = False,
        commit: bool = True
    ) -> bool:
        """
        Save required skills for a job description.
        
        Args:
            job_id: Job identifier
            skills: List of skill dictionaries with 'name', 'normalized_name',
                   'category', and optional 'importance_score'
            replace: If True, replace existing skills; if False, add to existing (default: False)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            True if successful
            
        Raises:
            JobRepositoryError: If save fails
        """
        try:
            job = self.get_job(job_id)
            
            if not job:
                raise JobRepositoryError(
                    f"Job not found",
                    details={'job_id': job_id}
                )
            
            # Clear existing skills if replace is True
            if replace:
                job.skills.clear()
                self.session.flush()
            
            # Add new skills
            self._add_skills_to_job(job, skills)
            
            if commit:
                self.session.commit()
            
            return True
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise JobRepositoryError(
                f"Failed to save job skills: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'job_id': job_id,
                    'skill_count': len(skills) if skills else 0
                }
            )
    
    def get_job_skills(self, job_id: str) -> List[Dict]:
        """
        Retrieve all required skills for a job description.
        
        Args:
            job_id: Job identifier
            
        Returns:
            List of skill dictionaries with 'id', 'name', 'normalized_name',
            'category', and 'importance_score'
            
        Raises:
            JobRepositoryError: If retrieval fails
        """
        try:
            job = self.get_job(job_id)
            
            if not job:
                return []
            
            # Query to get skills with importance scores from association table
            result = self.session.query(
                SkillModel,
                job_skills.c.importance_score
            ).join(
                job_skills,
                SkillModel.id == job_skills.c.skill_id
            ).filter(
                job_skills.c.job_id == job_id
            ).all()
            
            return [
                {
                    'id': skill.id,
                    'name': skill.name,
                    'normalized_name': skill.normalized_name,
                    'category': skill.category,
                    'importance_score': importance_score or 1.0
                }
                for skill, importance_score in result
            ]
            
        except Exception as e:
            raise JobRepositoryError(
                f"Failed to retrieve job skills: {str(e)}",
                details={'error_type': type(e).__name__, 'job_id': job_id}
            )
    
    def _add_skills_to_job(self, job: JobModel, skills: List[Dict]) -> None:
        """
        Internal method to add skills to a job.
        
        Args:
            job: JobModel object
            skills: List of skill dictionaries
        """
        for skill_data in skills:
            # Get or create skill
            skill = self._get_or_create_skill(
                name=skill_data['name'],
                normalized_name=skill_data['normalized_name'],
                category=skill_data['category']
            )
            
            # Add to job if not already present
            if skill not in job.skills:
                job.skills.append(skill)
                
                # Set importance score if provided
                importance_score = skill_data.get('importance_score', 1.0)
                if importance_score != 1.0:
                    # Update the association table with importance score
                    self.session.execute(
                        job_skills.update().where(
                            (job_skills.c.job_id == job.id) &
                            (job_skills.c.skill_id == skill.id)
                        ).values(importance_score=importance_score)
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
    
    def count(
        self,
        search: Optional[str] = None,
        company: Optional[str] = None
    ) -> int:
        """
        Count total number of job descriptions.
        
        Args:
            search: Optional search term to filter by title or description
            company: Filter by company name (optional)
            
        Returns:
            Total count of jobs
        """
        try:
            query = self.session.query(JobModel)
            
            filters = []
            
            if search:
                search_pattern = f"%{search}%"
                filters.append(
                    or_(
                        JobModel.title.ilike(search_pattern),
                        JobModel.description.ilike(search_pattern)
                    )
                )
            
            if company:
                filters.append(JobModel.company.ilike(f"%{company}%"))
            
            if filters:
                query = query.filter(*filters)
            
            return query.count()
            
        except Exception as e:
            raise JobRepositoryError(
                f"Failed to count jobs: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    def get_job_versions(self, job_id: str) -> List[Dict]:
        """
        Get version history for a job (simplified - returns current version info).
        
        Note: Full version history would require a separate versions table.
        This method returns the current version information.
        
        Args:
            job_id: Job identifier
            
        Returns:
            List with current version information
        """
        try:
            job = self.get_job(job_id)
            
            if not job:
                return []
            
            return [{
                'version': job.version,
                'created_at': job.created_at.isoformat() if job.created_at else None,
                'updated_at': job.updated_at.isoformat() if job.updated_at else None,
                'title': job.title,
                'company': job.company
            }]
            
        except Exception as e:
            raise JobRepositoryError(
                f"Failed to get job versions: {str(e)}",
                details={'error_type': type(e).__name__, 'job_id': job_id}
            )
