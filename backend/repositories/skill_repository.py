"""
SkillRepository for persisting and retrieving skills from the database.
Provides methods to manage skills, avoid duplicates, and support analytics queries.
"""

from typing import List, Optional, Dict, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_

from models.database import Skill as SkillModel, resume_skills, job_skills


class SkillRepositoryError(Exception):
    """Custom exception for skill repository errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class SkillRepository:
    """
    Repository for managing skills in the database.
    
    Provides methods to:
    - Get or create skills (avoiding duplicates)
    - Search for skills by name or category
    - Get skill frequency for analytics
    - Manage skill lifecycle
    """
    
    def __init__(self, session: Session):
        """
        Initialize the repository with a database session.
        
        Args:
            session: SQLAlchemy database session
        """
        self.session = session
    
    def get_or_create_skill(
        self,
        name: str,
        normalized_name: str,
        category: str,
        commit: bool = True
    ) -> SkillModel:
        """
        Get existing skill from database or create new one to avoid duplicates.
        
        This method first searches for a skill by normalized_name. If found,
        it returns the existing skill. Otherwise, it creates a new skill.
        
        Args:
            name: Display name of the skill (e.g., "JavaScript", "Python")
            normalized_name: Normalized version for matching (e.g., "javascript", "python")
            category: Skill category (e.g., "technical", "soft_skill", "certification")
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            SkillModel database object (existing or newly created)
            
        Raises:
            SkillRepositoryError: If operation fails
        """
        try:
            # Try to find existing skill by normalized name
            skill = self.session.query(SkillModel).filter(
                SkillModel.normalized_name == normalized_name
            ).first()
            
            if skill:
                return skill
            
            # Create new skill if not found
            skill = SkillModel(
                name=name,
                normalized_name=normalized_name,
                category=category
            )
            
            self.session.add(skill)
            
            if commit:
                self.session.commit()
                self.session.refresh(skill)
            else:
                self.session.flush()  # Get the skill ID without committing
            
            return skill
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise SkillRepositoryError(
                f"Failed to get or create skill: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'name': name,
                    'normalized_name': normalized_name,
                    'category': category
                }
            )

    def search_skills(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        limit: Optional[int] = None,
        exact_match: bool = False
    ) -> List[SkillModel]:
        """
        Search for skills by name or category.
        
        Args:
            query: Search term to match against skill name or normalized_name (optional)
            category: Filter by skill category (optional)
            limit: Maximum number of results to return (optional)
            exact_match: If True, use exact match; if False, use partial match (default: False)
            
        Returns:
            List of SkillModel objects matching the search criteria
            
        Raises:
            SkillRepositoryError: If search fails
        """
        try:
            db_query = self.session.query(SkillModel)
            
            # Apply filters
            filters = []
            
            if query:
                if exact_match:
                    # Exact match on normalized name
                    filters.append(SkillModel.normalized_name == query.lower())
                else:
                    # Partial match on name or normalized name
                    search_pattern = f"%{query.lower()}%"
                    filters.append(
                        or_(
                            SkillModel.name.ilike(search_pattern),
                            SkillModel.normalized_name.ilike(search_pattern)
                        )
                    )
            
            if category:
                filters.append(SkillModel.category == category)
            
            if filters:
                db_query = db_query.filter(*filters)
            
            # Order by name
            db_query = db_query.order_by(SkillModel.name)
            
            # Apply limit
            if limit is not None:
                db_query = db_query.limit(limit)
            
            return db_query.all()
            
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to search skills: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'query': query,
                    'category': category,
                    'limit': limit
                }
            )
    
    def get_skill_frequency(
        self,
        source: str = 'all',
        category: Optional[str] = None,
        limit: Optional[int] = None,
        min_count: int = 1
    ) -> List[Dict]:
        """
        Get skill frequency counts for analytics.
        
        This method counts how many times each skill appears across resumes,
        job descriptions, or both. Useful for analytics dashboards showing
        top skills, skill trends, and demand patterns.
        
        Args:
            source: Data source to count from ('resumes', 'jobs', or 'all', default: 'all')
            category: Filter by skill category (optional)
            limit: Maximum number of results to return (optional)
            min_count: Minimum frequency count to include (default: 1)
            
        Returns:
            List of dictionaries with skill information and frequency counts:
            [
                {
                    'skill_id': str,
                    'name': str,
                    'normalized_name': str,
                    'category': str,
                    'count': int,
                    'percentage': float  # percentage of total (if applicable)
                },
                ...
            ]
            
        Raises:
            SkillRepositoryError: If query fails
        """
        try:
            if source == 'resumes':
                # Count skills from resumes
                query = self.session.query(
                    SkillModel.id,
                    SkillModel.name,
                    SkillModel.normalized_name,
                    SkillModel.category,
                    func.count(resume_skills.c.resume_id).label('count')
                ).join(
                    resume_skills,
                    SkillModel.id == resume_skills.c.skill_id
                ).group_by(
                    SkillModel.id,
                    SkillModel.name,
                    SkillModel.normalized_name,
                    SkillModel.category
                )
                
            elif source == 'jobs':
                # Count skills from job descriptions
                query = self.session.query(
                    SkillModel.id,
                    SkillModel.name,
                    SkillModel.normalized_name,
                    SkillModel.category,
                    func.count(job_skills.c.job_id).label('count')
                ).join(
                    job_skills,
                    SkillModel.id == job_skills.c.skill_id
                ).group_by(
                    SkillModel.id,
                    SkillModel.name,
                    SkillModel.normalized_name,
                    SkillModel.category
                )
                
            else:  # 'all' - count from both resumes and jobs
                # Use UNION to combine counts from both sources
                resume_counts = self.session.query(
                    SkillModel.id,
                    func.count(resume_skills.c.resume_id).label('resume_count')
                ).join(
                    resume_skills,
                    SkillModel.id == resume_skills.c.skill_id
                ).group_by(SkillModel.id).subquery()
                
                job_counts = self.session.query(
                    SkillModel.id,
                    func.count(job_skills.c.job_id).label('job_count')
                ).join(
                    job_skills,
                    SkillModel.id == job_skills.c.skill_id
                ).group_by(SkillModel.id).subquery()
                
                query = self.session.query(
                    SkillModel.id,
                    SkillModel.name,
                    SkillModel.normalized_name,
                    SkillModel.category,
                    (
                        func.coalesce(resume_counts.c.resume_count, 0) +
                        func.coalesce(job_counts.c.job_count, 0)
                    ).label('count')
                ).outerjoin(
                    resume_counts,
                    SkillModel.id == resume_counts.c.id
                ).outerjoin(
                    job_counts,
                    SkillModel.id == job_counts.c.id
                )
            
            # Apply category filter
            if category:
                query = query.filter(SkillModel.category == category)
            
            # Apply minimum count filter
            if min_count > 1:
                query = query.having(func.count() >= min_count) if source != 'all' else query
            
            # Order by count descending
            query = query.order_by(desc('count'))
            
            # Apply limit
            if limit is not None:
                query = query.limit(limit)
            
            results = query.all()
            
            # Calculate total for percentage
            total_count = sum(result.count for result in results) if results else 0
            
            # Format results
            return [
                {
                    'skill_id': result.id,
                    'name': result.name,
                    'normalized_name': result.normalized_name,
                    'category': result.category,
                    'count': result.count,
                    'percentage': (result.count / total_count * 100) if total_count > 0 else 0.0
                }
                for result in results
            ]
            
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to get skill frequency: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'source': source,
                    'category': category,
                    'limit': limit
                }
            )
    
    def get_by_id(self, skill_id: str) -> Optional[SkillModel]:
        """
        Retrieve a skill by its ID.
        
        Args:
            skill_id: Skill identifier
            
        Returns:
            SkillModel object or None if not found
        """
        try:
            return self.session.query(SkillModel).filter(
                SkillModel.id == skill_id
            ).first()
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to retrieve skill: {str(e)}",
                details={'error_type': type(e).__name__, 'skill_id': skill_id}
            )
    
    def get_by_normalized_name(self, normalized_name: str) -> Optional[SkillModel]:
        """
        Retrieve a skill by its normalized name.
        
        Args:
            normalized_name: Normalized skill name
            
        Returns:
            SkillModel object or None if not found
        """
        try:
            return self.session.query(SkillModel).filter(
                SkillModel.normalized_name == normalized_name
            ).first()
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to retrieve skill by normalized name: {str(e)}",
                details={'error_type': type(e).__name__, 'normalized_name': normalized_name}
            )
    
    def list_all(
        self,
        category: Optional[str] = None,
        order_by: str = 'name',
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[SkillModel]:
        """
        List all skills with optional filtering and pagination.
        
        Args:
            category: Filter by skill category (optional)
            order_by: Field to order by ('name', 'category', default: 'name')
            limit: Maximum number of results (optional)
            offset: Number of results to skip (optional)
            
        Returns:
            List of SkillModel objects
        """
        try:
            query = self.session.query(SkillModel)
            
            # Apply category filter
            if category:
                query = query.filter(SkillModel.category == category)
            
            # Apply ordering
            if order_by == 'category':
                query = query.order_by(SkillModel.category, SkillModel.name)
            else:  # default to name
                query = query.order_by(SkillModel.name)
            
            # Apply pagination
            if offset is not None:
                query = query.offset(offset)
            
            if limit is not None:
                query = query.limit(limit)
            
            return query.all()
            
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to list skills: {str(e)}",
                details={'error_type': type(e).__name__, 'category': category}
            )
    
    def get_categories(self) -> List[str]:
        """
        Get all unique skill categories.
        
        Returns:
            List of unique category names
        """
        try:
            result = self.session.query(
                SkillModel.category
            ).distinct().order_by(SkillModel.category).all()
            
            return [row.category for row in result]
            
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to get skill categories: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    def count(self, category: Optional[str] = None) -> int:
        """
        Count total number of skills.
        
        Args:
            category: Filter by skill category (optional)
            
        Returns:
            Total count of skills
        """
        try:
            query = self.session.query(SkillModel)
            
            if category:
                query = query.filter(SkillModel.category == category)
            
            return query.count()
            
        except Exception as e:
            raise SkillRepositoryError(
                f"Failed to count skills: {str(e)}",
                details={'error_type': type(e).__name__, 'category': category}
            )
    
    def delete(self, skill_id: str, commit: bool = True) -> bool:
        """
        Delete a skill from the database.
        
        Note: This will cascade delete all associations with resumes, jobs, and matches.
        Use with caution.
        
        Args:
            skill_id: Skill identifier
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            SkillRepositoryError: If deletion fails
        """
        try:
            skill = self.get_by_id(skill_id)
            
            if not skill:
                return False
            
            self.session.delete(skill)
            
            if commit:
                self.session.commit()
            
            return True
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise SkillRepositoryError(
                f"Failed to delete skill: {str(e)}",
                details={'error_type': type(e).__name__, 'skill_id': skill_id}
            )
    
    def update(
        self,
        skill_id: str,
        name: Optional[str] = None,
        normalized_name: Optional[str] = None,
        category: Optional[str] = None,
        commit: bool = True
    ) -> Optional[SkillModel]:
        """
        Update skill fields.
        
        Args:
            skill_id: Skill identifier
            name: New skill name (optional)
            normalized_name: New normalized name (optional)
            category: New category (optional)
            commit: Whether to commit the transaction (default: True)
            
        Returns:
            Updated SkillModel or None if not found
            
        Raises:
            SkillRepositoryError: If update fails
        """
        try:
            skill = self.get_by_id(skill_id)
            
            if not skill:
                return None
            
            # Update fields if provided
            if name is not None:
                skill.name = name
            if normalized_name is not None:
                skill.normalized_name = normalized_name
            if category is not None:
                skill.category = category
            
            if commit:
                self.session.commit()
                self.session.refresh(skill)
            
            return skill
            
        except Exception as e:
            if commit:
                self.session.rollback()
            raise SkillRepositoryError(
                f"Failed to update skill: {str(e)}",
                details={'error_type': type(e).__name__, 'skill_id': skill_id}
            )
