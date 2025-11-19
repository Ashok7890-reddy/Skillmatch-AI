"""
AnalyticsEngine for generating insights and statistics from match results and skills data.
Provides methods for skill frequency analysis, trends, candidate statistics, and match distributions.
"""

from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, extract
from collections import defaultdict

from models.database import (
    MatchResult as MatchResultModel,
    Resume as ResumeModel,
    JobDescription as JobModel,
    Skill as SkillModel,
    resume_skills,
    job_skills,
    matched_skills
)


class AnalyticsEngineError(Exception):
    """Custom exception for analytics engine errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class AnalyticsEngine:
    """
    Analytics engine for generating insights from recruitment data.
    
    Provides methods to:
    - Get top skills across candidates and jobs
    - Analyze skill trends over time
    - Calculate candidate pool statistics
    - Generate match score distributions
    - Support date range filtering for all analytics
    """
    
    def __init__(self, session: Session, cache_ttl: int = 300):
        """
        Initialize the analytics engine with a database session.
        
        Args:
            session: SQLAlchemy database session
            cache_ttl: Cache time-to-live in seconds (default: 300 = 5 minutes)
        """
        self.session = session
        self.cache_ttl = cache_ttl
        self._cache = {}
        self._cache_timestamps = {}
    
    def get_top_skills(
        self,
        limit: int = 10,
        source: str = 'all',
        category: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        use_cache: bool = True
    ) -> List[Dict]:
        """
        Get the top N most frequently occurring skills.
        
        This method aggregates skills from resumes, job descriptions, or both,
        and returns the most common skills with their frequency counts.
        
        Args:
            limit: Maximum number of skills to return (default: 10)
            source: Data source ('resumes', 'jobs', or 'all', default: 'all')
            category: Filter by skill category (optional)
            start_date: Filter by date >= start_date (optional)
            end_date: Filter by date <= end_date (optional)
            use_cache: Whether to use cached results (default: True)
            
        Returns:
            List of dictionaries with skill information:
            [
                {
                    'skill_id': str,
                    'name': str,
                    'normalized_name': str,
                    'category': str,
                    'count': int,
                    'percentage': float
                },
                ...
            ]
            
        Raises:
            AnalyticsEngineError: If query fails
        """
        # Check cache
        cache_key = f"top_skills_{limit}_{source}_{category}_{start_date}_{end_date}"
        if use_cache and self._is_cache_valid(cache_key):
            return self._cache[cache_key]
        
        try:
            if source == 'resumes':
                results = self._get_top_skills_from_resumes(
                    limit, category, start_date, end_date
                )
            elif source == 'jobs':
                results = self._get_top_skills_from_jobs(
                    limit, category, start_date, end_date
                )
            else:  # 'all'
                results = self._get_top_skills_combined(
                    limit, category, start_date, end_date
                )
            
            # Cache results
            if use_cache:
                self._set_cache(cache_key, results)
            
            return results
            
        except Exception as e:
            raise AnalyticsEngineError(
                f"Failed to get top skills: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'limit': limit,
                    'source': source,
                    'category': category
                }
            )
    
    def get_skill_trends(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        top_n: int = 10,
        interval: str = 'week',
        source: str = 'jobs',
        use_cache: bool = True
    ) -> Dict[str, List[Dict]]:
        """
        Get skill demand trends over time.
        
        This method analyzes how skill frequency changes over time periods,
        useful for identifying emerging skills and declining technologies.
        
        Args:
            start_date: Start of date range (default: 90 days ago)
            end_date: End of date range (default: now)
            top_n: Number of top skills to track (default: 10)
            interval: Time interval ('day', 'week', 'month', default: 'week')
            source: Data source ('resumes', 'jobs', default: 'jobs')
            use_cache: Whether to use cached results (default: True)
            
        Returns:
            Dictionary mapping skill names to time series data:
            {
                'Python': [
                    {'date': '2025-01-01', 'count': 15},
                    {'date': '2025-01-08', 'count': 18},
                    ...
                ],
                'JavaScript': [...],
                ...
            }
            
        Raises:
            AnalyticsEngineError: If query fails
        """
        # Set default date range if not provided
        if end_date is None:
            end_date = datetime.utcnow()
        if start_date is None:
            start_date = end_date - timedelta(days=90)
        
        # Check cache
        cache_key = f"skill_trends_{start_date}_{end_date}_{top_n}_{interval}_{source}"
        if use_cache and self._is_cache_valid(cache_key):
            return self._cache[cache_key]
        
        try:
            # First, get the top N skills in the date range
            top_skills = self.get_top_skills(
                limit=top_n,
                source=source,
                start_date=start_date,
                end_date=end_date,
                use_cache=False
            )
            
            if not top_skills:
                return {}
            
            skill_ids = [skill['skill_id'] for skill in top_skills]
            skill_names = {skill['skill_id']: skill['name'] for skill in top_skills}
            
            # Get time series data for these skills
            trends = {}
            
            if source == 'resumes':
                trends = self._get_resume_skill_trends(
                    skill_ids, start_date, end_date, interval
                )
            else:  # 'jobs'
                trends = self._get_job_skill_trends(
                    skill_ids, start_date, end_date, interval
                )
            
            # Map skill IDs to names
            result = {
                skill_names[skill_id]: data
                for skill_id, data in trends.items()
                if skill_id in skill_names
            }
            
            # Cache results
            if use_cache:
                self._set_cache(cache_key, result)
            
            return result
            
        except Exception as e:
            raise AnalyticsEngineError(
                f"Failed to get skill trends: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'start_date': start_date,
                    'end_date': end_date,
                    'top_n': top_n
                }
            )
    
    def get_candidate_statistics(
        self,
        job_id: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        use_cache: bool = True
    ) -> Dict:
        """
        Get statistics about the candidate pool.
        
        This method provides aggregate metrics about candidates including
        total count, average match scores, and qualification level distribution.
        
        Args:
            job_id: Filter by specific job (optional, if None returns overall stats)
            start_date: Filter by date >= start_date (optional)
            end_date: Filter by date <= end_date (optional)
            use_cache: Whether to use cached results (default: True)
            
        Returns:
            Dictionary with candidate statistics:
            {
                'total_candidates': int,
                'total_resumes_processed': int,
                'average_match_score': float,
                'median_match_score': float,
                'qualification_distribution': {
                    'Strong Match': int,
                    'Good Match': int,
                    'Moderate Match': int,
                    'Weak Match': int
                },
                'date_range': {
                    'start': str,
                    'end': str
                }
            }
            
        Raises:
            AnalyticsEngineError: If query fails
        """
        # Check cache
        cache_key = f"candidate_stats_{job_id}_{start_date}_{end_date}"
        if use_cache and self._is_cache_valid(cache_key):
            return self._cache[cache_key]
        
        try:
            # Build base query
            query = self.session.query(MatchResultModel)
            
            # Apply filters
            filters = []
            if job_id:
                filters.append(MatchResultModel.job_id == job_id)
            if start_date:
                filters.append(MatchResultModel.created_at >= start_date)
            if end_date:
                filters.append(MatchResultModel.created_at <= end_date)
            
            if filters:
                query = query.filter(and_(*filters))
            
            # Get all match results
            matches = query.all()
            
            if not matches:
                return {
                    'total_candidates': 0,
                    'total_resumes_processed': 0,
                    'average_match_score': 0.0,
                    'median_match_score': 0.0,
                    'qualification_distribution': {
                        'Strong Match': 0,
                        'Good Match': 0,
                        'Moderate Match': 0,
                        'Weak Match': 0
                    },
                    'date_range': {
                        'start': start_date.isoformat() if start_date else None,
                        'end': end_date.isoformat() if end_date else None
                    }
                }
            
            # Calculate statistics
            match_scores = [m.match_score for m in matches]
            unique_resumes = set(m.resume_id for m in matches)
            
            # Calculate average
            avg_score = sum(match_scores) / len(match_scores)
            
            # Calculate median
            sorted_scores = sorted(match_scores)
            n = len(sorted_scores)
            if n % 2 == 0:
                median_score = (sorted_scores[n//2 - 1] + sorted_scores[n//2]) / 2
            else:
                median_score = sorted_scores[n//2]
            
            # Count qualification levels
            qual_distribution = {
                'Strong Match': 0,
                'Good Match': 0,
                'Moderate Match': 0,
                'Weak Match': 0
            }
            
            for match in matches:
                level = match.qualification_level or match.get_qualification_level()
                if level in qual_distribution:
                    qual_distribution[level] += 1
            
            result = {
                'total_candidates': len(matches),
                'total_resumes_processed': len(unique_resumes),
                'average_match_score': round(avg_score, 2),
                'median_match_score': round(median_score, 2),
                'qualification_distribution': qual_distribution,
                'date_range': {
                    'start': start_date.isoformat() if start_date else None,
                    'end': end_date.isoformat() if end_date else None
                }
            }
            
            # Cache results
            if use_cache:
                self._set_cache(cache_key, result)
            
            return result
            
        except Exception as e:
            raise AnalyticsEngineError(
                f"Failed to get candidate statistics: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'job_id': job_id
                }
            )
    
    def get_match_score_distribution(
        self,
        job_id: Optional[str] = None,
        bin_size: int = 10,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        use_cache: bool = True
    ) -> Dict[str, int]:
        """
        Get the distribution of match scores across bins.
        
        This method groups match scores into bins (e.g., 0-10, 10-20, etc.)
        and counts how many matches fall into each bin.
        
        Args:
            job_id: Filter by specific job (optional)
            bin_size: Size of each bin (default: 10)
            start_date: Filter by date >= start_date (optional)
            end_date: Filter by date <= end_date (optional)
            use_cache: Whether to use cached results (default: True)
            
        Returns:
            Dictionary mapping score ranges to counts:
            {
                '0-10': 5,
                '10-20': 12,
                '20-30': 18,
                ...
                '90-100': 8
            }
            
        Raises:
            AnalyticsEngineError: If query fails
        """
        # Check cache
        cache_key = f"match_distribution_{job_id}_{bin_size}_{start_date}_{end_date}"
        if use_cache and self._is_cache_valid(cache_key):
            return self._cache[cache_key]
        
        try:
            # Build query
            query = self.session.query(MatchResultModel.match_score)
            
            # Apply filters
            filters = []
            if job_id:
                filters.append(MatchResultModel.job_id == job_id)
            if start_date:
                filters.append(MatchResultModel.created_at >= start_date)
            if end_date:
                filters.append(MatchResultModel.created_at <= end_date)
            
            if filters:
                query = query.filter(and_(*filters))
            
            # Get all scores
            scores = [row[0] for row in query.all()]
            
            # Initialize bins
            num_bins = 100 // bin_size + (1 if 100 % bin_size != 0 else 0)
            distribution = {}
            
            for i in range(num_bins):
                bin_start = i * bin_size
                bin_end = min((i + 1) * bin_size, 100)
                bin_label = f"{bin_start}-{bin_end}"
                distribution[bin_label] = 0
            
            # Count scores in each bin
            for score in scores:
                bin_index = min(int(score // bin_size), num_bins - 1)
                bin_start = bin_index * bin_size
                bin_end = min((bin_index + 1) * bin_size, 100)
                bin_label = f"{bin_start}-{bin_end}"
                distribution[bin_label] += 1
            
            # Cache results
            if use_cache:
                self._set_cache(cache_key, distribution)
            
            return distribution
            
        except Exception as e:
            raise AnalyticsEngineError(
                f"Failed to get match score distribution: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'job_id': job_id,
                    'bin_size': bin_size
                }
            )
    
    # Helper methods for data aggregation
    
    def _get_top_skills_from_resumes(
        self,
        limit: int,
        category: Optional[str],
        start_date: Optional[datetime],
        end_date: Optional[datetime]
    ) -> List[Dict]:
        """Get top skills from resumes with date filtering."""
        query = self.session.query(
            SkillModel.id,
            SkillModel.name,
            SkillModel.normalized_name,
            SkillModel.category,
            func.count(resume_skills.c.resume_id).label('count')
        ).join(
            resume_skills,
            SkillModel.id == resume_skills.c.skill_id
        )
        
        # Join with resumes for date filtering
        if start_date or end_date:
            query = query.join(
                ResumeModel,
                ResumeModel.id == resume_skills.c.resume_id
            )
            
            if start_date:
                query = query.filter(ResumeModel.uploaded_at >= start_date)
            if end_date:
                query = query.filter(ResumeModel.uploaded_at <= end_date)
        
        # Apply category filter
        if category:
            query = query.filter(SkillModel.category == category)
        
        # Group and order
        query = query.group_by(
            SkillModel.id,
            SkillModel.name,
            SkillModel.normalized_name,
            SkillModel.category
        ).order_by(desc('count')).limit(limit)
        
        results = query.all()
        
        # Calculate total for percentages
        total_count = sum(r.count for r in results) if results else 0
        
        return [
            {
                'skill_id': r.id,
                'name': r.name,
                'normalized_name': r.normalized_name,
                'category': r.category,
                'count': r.count,
                'percentage': round((r.count / total_count * 100), 2) if total_count > 0 else 0.0
            }
            for r in results
        ]
    
    def _get_top_skills_from_jobs(
        self,
        limit: int,
        category: Optional[str],
        start_date: Optional[datetime],
        end_date: Optional[datetime]
    ) -> List[Dict]:
        """Get top skills from job descriptions with date filtering."""
        query = self.session.query(
            SkillModel.id,
            SkillModel.name,
            SkillModel.normalized_name,
            SkillModel.category,
            func.count(job_skills.c.job_id).label('count')
        ).join(
            job_skills,
            SkillModel.id == job_skills.c.skill_id
        )
        
        # Join with jobs for date filtering
        if start_date or end_date:
            query = query.join(
                JobModel,
                JobModel.id == job_skills.c.job_id
            )
            
            if start_date:
                query = query.filter(JobModel.created_at >= start_date)
            if end_date:
                query = query.filter(JobModel.created_at <= end_date)
        
        # Apply category filter
        if category:
            query = query.filter(SkillModel.category == category)
        
        # Group and order
        query = query.group_by(
            SkillModel.id,
            SkillModel.name,
            SkillModel.normalized_name,
            SkillModel.category
        ).order_by(desc('count')).limit(limit)
        
        results = query.all()
        
        # Calculate total for percentages
        total_count = sum(r.count for r in results) if results else 0
        
        return [
            {
                'skill_id': r.id,
                'name': r.name,
                'normalized_name': r.normalized_name,
                'category': r.category,
                'count': r.count,
                'percentage': round((r.count / total_count * 100), 2) if total_count > 0 else 0.0
            }
            for r in results
        ]
    
    def _get_top_skills_combined(
        self,
        limit: int,
        category: Optional[str],
        start_date: Optional[datetime],
        end_date: Optional[datetime]
    ) -> List[Dict]:
        """Get top skills from both resumes and jobs combined."""
        # Get skills from both sources
        resume_skills_data = self._get_top_skills_from_resumes(
            limit * 2,  # Get more to ensure we have enough after combining
            category,
            start_date,
            end_date
        )
        
        job_skills_data = self._get_top_skills_from_jobs(
            limit * 2,
            category,
            start_date,
            end_date
        )
        
        # Combine counts by skill_id
        combined = {}
        
        for skill in resume_skills_data:
            skill_id = skill['skill_id']
            combined[skill_id] = {
                'skill_id': skill_id,
                'name': skill['name'],
                'normalized_name': skill['normalized_name'],
                'category': skill['category'],
                'count': skill['count']
            }
        
        for skill in job_skills_data:
            skill_id = skill['skill_id']
            if skill_id in combined:
                combined[skill_id]['count'] += skill['count']
            else:
                combined[skill_id] = {
                    'skill_id': skill_id,
                    'name': skill['name'],
                    'normalized_name': skill['normalized_name'],
                    'category': skill['category'],
                    'count': skill['count']
                }
        
        # Sort by count and take top N
        sorted_skills = sorted(
            combined.values(),
            key=lambda x: x['count'],
            reverse=True
        )[:limit]
        
        # Calculate percentages
        total_count = sum(s['count'] for s in sorted_skills) if sorted_skills else 0
        
        for skill in sorted_skills:
            skill['percentage'] = round(
                (skill['count'] / total_count * 100), 2
            ) if total_count > 0 else 0.0
        
        return sorted_skills
    
    def _get_resume_skill_trends(
        self,
        skill_ids: List[str],
        start_date: datetime,
        end_date: datetime,
        interval: str
    ) -> Dict[str, List[Dict]]:
        """Get time series data for skills from resumes."""
        trends = defaultdict(list)
        
        # Determine date grouping based on interval
        if interval == 'day':
            date_trunc = func.date(ResumeModel.uploaded_at)
        elif interval == 'week':
            # Group by week (year + week number)
            date_trunc = func.strftime('%Y-W%W', ResumeModel.uploaded_at)
        else:  # month
            date_trunc = func.strftime('%Y-%m', ResumeModel.uploaded_at)
        
        for skill_id in skill_ids:
            query = self.session.query(
                date_trunc.label('period'),
                func.count(resume_skills.c.resume_id).label('count')
            ).join(
                resume_skills,
                ResumeModel.id == resume_skills.c.resume_id
            ).filter(
                resume_skills.c.skill_id == skill_id,
                ResumeModel.uploaded_at >= start_date,
                ResumeModel.uploaded_at <= end_date
            ).group_by('period').order_by('period')
            
            results = query.all()
            
            trends[skill_id] = [
                {'date': str(r.period), 'count': r.count}
                for r in results
            ]
        
        return dict(trends)
    
    def _get_job_skill_trends(
        self,
        skill_ids: List[str],
        start_date: datetime,
        end_date: datetime,
        interval: str
    ) -> Dict[str, List[Dict]]:
        """Get time series data for skills from job descriptions."""
        trends = defaultdict(list)
        
        # Determine date grouping based on interval
        if interval == 'day':
            date_trunc = func.date(JobModel.created_at)
        elif interval == 'week':
            date_trunc = func.strftime('%Y-W%W', JobModel.created_at)
        else:  # month
            date_trunc = func.strftime('%Y-%m', JobModel.created_at)
        
        for skill_id in skill_ids:
            query = self.session.query(
                date_trunc.label('period'),
                func.count(job_skills.c.job_id).label('count')
            ).join(
                job_skills,
                JobModel.id == job_skills.c.job_id
            ).filter(
                job_skills.c.skill_id == skill_id,
                JobModel.created_at >= start_date,
                JobModel.created_at <= end_date
            ).group_by('period').order_by('period')
            
            results = query.all()
            
            trends[skill_id] = [
                {'date': str(r.period), 'count': r.count}
                for r in results
            ]
        
        return dict(trends)
    
    # Cache management methods
    
    def _is_cache_valid(self, key: str) -> bool:
        """Check if cached data is still valid."""
        if key not in self._cache:
            return False
        
        if key not in self._cache_timestamps:
            return False
        
        age = (datetime.utcnow() - self._cache_timestamps[key]).total_seconds()
        return age < self.cache_ttl
    
    def _set_cache(self, key: str, value: any):
        """Store data in cache with timestamp."""
        self._cache[key] = value
        self._cache_timestamps[key] = datetime.utcnow()
    
    def clear_cache(self):
        """Clear all cached data."""
        self._cache.clear()
        self._cache_timestamps.clear()
