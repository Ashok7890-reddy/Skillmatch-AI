"""
MatchResultRepository for persisting and retrieving match results from the database.
Provides methods to save, retrieve, and query match results.
"""

from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_

from models.database import MatchResult as MatchResultModel, Skill as SkillModel
from services.matching_engine import MatchResult, ExtractedSkill


class MatchResultRepositoryError(Exception):
    """Custom exception for match result repository errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class MatchResultRepository:
    """
    Repository for managing match results in the database.
    
    Provides methods to:
    - Save match results to database
    - Retrieve match results by ID, job_id, or resume_id
    - Query match results with filtering
    - Convert between domain objects and database models
    """
    
    def __init__(self, session: Session):
        """
        Initialize the repository with a database session.
        
        Args:
            session: SQLAlchemy database session
        """
        self.session = session
    
    def save_match_result(
        self,
        match_result: MatchResult,
        commit: bool = True
    ) -> MatchResultModel:
        """
        Save a match result to the database.
        
        This method:
        1. Creates a MatchResult database record
        2. Links matched and missing skills
        3. Commits the transaction (if commit=True)
        
        Args:
            match_result: MatchResult domain object to save
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            Saved MatchResultModel database object
            
        Raises:
            MatchResultRepositoryError: If save operation fails
        """
        try:
            # Create match result model
            db_match_result = MatchResultModel(
                resume_id=match_result.resume_id,
                job_id=match_result.job_id,
                match_score=match_result.match_score,
                skill_overlap_percentage=match_result.skill_overlap_percentage,
                qualification_level=match_result.qualification_level,
                created_at=match_result.created_at or datetime.utcnow()
            )
            
            # Add matched skills to the relationship
            # We need to get or create skill records in the database
            for skill in match_result.matched_skills:
                db_skill = self._get_or_create_skill(skill)
                db_match_result.matched_skills.append(db_skill)
            
            # Note: Missing skills are not stored in matched_skills table
            # They can be computed on retrieval by comparing job skills with matched skills
            
            # Add to session
            self.session.add(db_match_result)
            
            # Commit if requested
            if commit:
                self.session.commit()
                self.session.refresh(db_match_result)
            
            return db_match_result
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise MatchResultRepositoryError(
                f"Failed to save match result: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'resume_id': match_result.resume_id,
                    'job_id': match_result.job_id
                }
            )
    
    def get_match_by_id(self, match_id: str) -> Optional[MatchResultModel]:
        """
        Retrieve a match result by its ID.
        
        Args:
            match_id: Match result identifier
            
        Returns:
            MatchResultModel object or None if not found
        """
        try:
            return self.session.query(MatchResultModel).filter(
                MatchResultModel.id == match_id
            ).first()
        except Exception as e:
            raise MatchResultRepositoryError(
                f"Failed to retrieve match result: {str(e)}",
                details={'error_type': type(e).__name__, 'match_id': match_id}
            )
    
    def get_matches_by_job(
        self,
        job_id: str,
        limit: Optional[int] = None,
        min_score: Optional[float] = None,
        max_score: Optional[float] = None,
        order_by_score: bool = True
    ) -> List[MatchResultModel]:
        """
        Retrieve all match results for a specific job.
        
        Args:
            job_id: Job description identifier
            limit: Maximum number of results to return (optional)
            min_score: Minimum match score filter (optional)
            max_score: Maximum match score filter (optional)
            order_by_score: Whether to order by match score descending (default: True)
            
        Returns:
            List of MatchResultModel objects
            
        Raises:
            MatchResultRepositoryError: If query fails
        """
        try:
            query = self.session.query(MatchResultModel).filter(
                MatchResultModel.job_id == job_id
            )
            
            # Apply score filters
            if min_score is not None:
                query = query.filter(MatchResultModel.match_score >= min_score)
            
            if max_score is not None:
                query = query.filter(MatchResultModel.match_score <= max_score)
            
            # Order by score if requested
            if order_by_score:
                query = query.order_by(desc(MatchResultModel.match_score))
            else:
                query = query.order_by(desc(MatchResultModel.created_at))
            
            # Apply limit
            if limit is not None:
                query = query.limit(limit)
            
            return query.all()
            
        except Exception as e:
            raise MatchResultRepositoryError(
                f"Failed to retrieve matches by job: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'job_id': job_id,
                    'limit': limit
                }
            )
    
    def get_matches_by_resume(
        self,
        resume_id: str,
        limit: Optional[int] = None,
        order_by_score: bool = True
    ) -> List[MatchResultModel]:
        """
        Retrieve all match results for a specific resume.
        
        Args:
            resume_id: Resume identifier
            limit: Maximum number of results to return (optional)
            order_by_score: Whether to order by match score descending (default: True)
            
        Returns:
            List of MatchResultModel objects
            
        Raises:
            MatchResultRepositoryError: If query fails
        """
        try:
            query = self.session.query(MatchResultModel).filter(
                MatchResultModel.resume_id == resume_id
            )
            
            # Order by score or date
            if order_by_score:
                query = query.order_by(desc(MatchResultModel.match_score))
            else:
                query = query.order_by(desc(MatchResultModel.created_at))
            
            # Apply limit
            if limit is not None:
                query = query.limit(limit)
            
            return query.all()
            
        except Exception as e:
            raise MatchResultRepositoryError(
                f"Failed to retrieve matches by resume: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'resume_id': resume_id,
                    'limit': limit
                }
            )
    
    def get_match_details(self, match_id: str) -> Optional[Dict]:
        """
        Get detailed match information including related entities.
        
        Args:
            match_id: Match result identifier
            
        Returns:
            Dictionary with detailed match information or None if not found
        """
        try:
            match = self.get_match_by_id(match_id)
            
            if not match:
                return None
            
            # Get matched skills
            matched_skills = [
                {
                    'id': skill.id,
                    'name': skill.name,
                    'normalized_name': skill.normalized_name,
                    'category': skill.category
                }
                for skill in match.matched_skills
            ]
            
            # Calculate missing skills (job skills not in matched skills)
            missing_skills = []
            if match.job and match.job.skills:
                matched_skill_ids = {skill.id for skill in match.matched_skills}
                missing_skills = [
                    {
                        'id': skill.id,
                        'name': skill.name,
                        'normalized_name': skill.normalized_name,
                        'category': skill.category
                    }
                    for skill in match.job.skills
                    if skill.id not in matched_skill_ids
                ]
            
            # Build detailed response
            return {
                'id': match.id,
                'resume_id': match.resume_id,
                'job_id': match.job_id,
                'match_score': match.match_score,
                'skill_overlap_percentage': match.skill_overlap_percentage,
                'qualification_level': match.qualification_level,
                'created_at': match.created_at.isoformat() if match.created_at else None,
                'resume': {
                    'id': match.resume.id,
                    'candidate_name': match.resume.candidate_name,
                    'uploaded_at': match.resume.uploaded_at.isoformat() if match.resume.uploaded_at else None
                } if match.resume else None,
                'job': {
                    'id': match.job.id,
                    'title': match.job.title,
                    'company': match.job.company,
                    'created_at': match.job.created_at.isoformat() if match.job.created_at else None
                } if match.job else None,
                'matched_skills': matched_skills,
                'missing_skills': missing_skills
            }
            
        except Exception as e:
            raise MatchResultRepositoryError(
                f"Failed to get match details: {str(e)}",
                details={'error_type': type(e).__name__, 'match_id': match_id}
            )
    
    def query_matches(
        self,
        job_id: Optional[str] = None,
        resume_id: Optional[str] = None,
        min_score: Optional[float] = None,
        max_score: Optional[float] = None,
        qualification_level: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        order_by_score: bool = True
    ) -> List[MatchResultModel]:
        """
        Query match results with multiple filters.
        
        Args:
            job_id: Filter by job ID (optional)
            resume_id: Filter by resume ID (optional)
            min_score: Minimum match score (optional)
            max_score: Maximum match score (optional)
            qualification_level: Filter by qualification level (optional)
            start_date: Filter by created_at >= start_date (optional)
            end_date: Filter by created_at <= end_date (optional)
            limit: Maximum number of results (optional)
            offset: Number of results to skip (optional)
            order_by_score: Whether to order by score descending (default: True)
            
        Returns:
            List of MatchResultModel objects
            
        Raises:
            MatchResultRepositoryError: If query fails
        """
        try:
            query = self.session.query(MatchResultModel)
            
            # Apply filters
            filters = []
            
            if job_id is not None:
                filters.append(MatchResultModel.job_id == job_id)
            
            if resume_id is not None:
                filters.append(MatchResultModel.resume_id == resume_id)
            
            if min_score is not None:
                filters.append(MatchResultModel.match_score >= min_score)
            
            if max_score is not None:
                filters.append(MatchResultModel.match_score <= max_score)
            
            if qualification_level is not None:
                filters.append(MatchResultModel.qualification_level == qualification_level)
            
            if start_date is not None:
                filters.append(MatchResultModel.created_at >= start_date)
            
            if end_date is not None:
                filters.append(MatchResultModel.created_at <= end_date)
            
            if filters:
                query = query.filter(and_(*filters))
            
            # Order results
            if order_by_score:
                query = query.order_by(desc(MatchResultModel.match_score))
            else:
                query = query.order_by(desc(MatchResultModel.created_at))
            
            # Apply pagination
            if offset is not None:
                query = query.offset(offset)
            
            if limit is not None:
                query = query.limit(limit)
            
            return query.all()
            
        except Exception as e:
            raise MatchResultRepositoryError(
                f"Failed to query matches: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'filters': {
                        'job_id': job_id,
                        'resume_id': resume_id,
                        'min_score': min_score,
                        'max_score': max_score
                    }
                }
            )
    
    def delete_match(self, match_id: str, commit: bool = True) -> bool:
        """
        Delete a match result from the database.
        
        Args:
            match_id: Match result identifier
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            MatchResultRepositoryError: If delete operation fails
        """
        try:
            match = self.get_match_by_id(match_id)
            
            if not match:
                return False
            
            self.session.delete(match)
            
            if commit:
                self.session.commit()
            
            return True
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise MatchResultRepositoryError(
                f"Failed to delete match result: {str(e)}",
                details={'error_type': type(e).__name__, 'match_id': match_id}
            )
    
    def _get_or_create_skill(self, extracted_skill: ExtractedSkill) -> SkillModel:
        """
        Get existing skill from database or create new one.
        
        Args:
            extracted_skill: ExtractedSkill object
            
        Returns:
            SkillModel database object
        """
        # Try to find existing skill by normalized name
        skill = self.session.query(SkillModel).filter(
            SkillModel.normalized_name == extracted_skill.normalized_name
        ).first()
        
        if skill:
            return skill
        
        # Create new skill
        skill = SkillModel(
            name=extracted_skill.name,
            normalized_name=extracted_skill.normalized_name,
            category=extracted_skill.category
        )
        
        self.session.add(skill)
        # Don't commit here - let the caller control the transaction
        
        return skill
    
    def count_matches(
        self,
        job_id: Optional[str] = None,
        resume_id: Optional[str] = None,
        min_score: Optional[float] = None
    ) -> int:
        """
        Count match results with optional filters.
        
        Args:
            job_id: Filter by job ID (optional)
            resume_id: Filter by resume ID (optional)
            min_score: Minimum match score (optional)
            
        Returns:
            Count of matching results
        """
        try:
            query = self.session.query(MatchResultModel)
            
            if job_id is not None:
                query = query.filter(MatchResultModel.job_id == job_id)
            
            if resume_id is not None:
                query = query.filter(MatchResultModel.resume_id == resume_id)
            
            if min_score is not None:
                query = query.filter(MatchResultModel.match_score >= min_score)
            
            return query.count()
            
        except Exception as e:
            raise MatchResultRepositoryError(
                f"Failed to count matches: {str(e)}",
                details={'error_type': type(e).__name__}
            )
