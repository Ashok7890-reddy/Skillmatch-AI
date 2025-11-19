"""
Report Formatter for SkillMatch AI
Provides consistent formatting for match results and analytics data across different export formats.
"""
from datetime import datetime
from typing import List, Dict, Any, Optional


class ReportFormatterError(Exception):
    """Custom exception for report formatter errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ReportFormatter:
    """
    Formatter class for preparing data for export reports.
    
    Provides consistent formatting for:
    - Match results (for PDF and CSV exports)
    - Analytics data (for PDF exports)
    - Metadata and timestamps
    """
    
    @staticmethod
    def format_match_results(
        match_results: List[Any],
        include_metadata: bool = True,
        sort_by_score: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Format match results for export.
        
        Args:
            match_results: List of MatchResult objects or dictionaries
            include_metadata: Whether to include metadata fields
            sort_by_score: Whether to sort results by match score (descending)
            
        Returns:
            List of formatted match result dictionaries
            
        Raises:
            ReportFormatterError: If formatting fails
        """
        try:
            formatted_results = []
            
            for match in match_results:
                # Handle both ORM objects and dictionaries
                if hasattr(match, '__dict__'):
                    # It's an ORM object
                    formatted = {
                        'match_id': getattr(match, 'id', None),
                        'resume_id': getattr(match, 'resume_id', None),
                        'job_id': getattr(match, 'job_id', None),
                        'candidate_name': getattr(match, 'candidate_name', 'Unknown'),
                        'match_score': round(getattr(match, 'match_score', 0), 2),
                        'skill_overlap_percentage': round(getattr(match, 'skill_overlap_percentage', 0), 2),
                        'qualification_level': getattr(match, 'qualification_level', 'N/A'),
                    }
                    
                    # Add matched and missing skills
                    matched_skills = getattr(match, 'matched_skills', [])
                    missing_skills = getattr(match, 'missing_skills', [])
                    
                    formatted['matched_skills'] = ReportFormatter._format_skills(matched_skills)
                    formatted['missing_skills'] = ReportFormatter._format_skills(missing_skills)
                    
                    if include_metadata:
                        created_at = getattr(match, 'created_at', None)
                        formatted['created_at'] = ReportFormatter._format_timestamp(created_at)
                        
                else:
                    # It's already a dictionary
                    formatted = {
                        'match_id': match.get('id') or match.get('match_id'),
                        'resume_id': match.get('resume_id'),
                        'job_id': match.get('job_id'),
                        'candidate_name': match.get('candidate_name', 'Unknown'),
                        'match_score': round(match.get('match_score', 0), 2),
                        'skill_overlap_percentage': round(match.get('skill_overlap_percentage', 0), 2),
                        'qualification_level': match.get('qualification_level', 'N/A'),
                        'matched_skills': ReportFormatter._format_skills(match.get('matched_skills', [])),
                        'missing_skills': ReportFormatter._format_skills(match.get('missing_skills', [])),
                    }
                    
                    if include_metadata:
                        formatted['created_at'] = ReportFormatter._format_timestamp(
                            match.get('created_at')
                        )
                
                formatted_results.append(formatted)
            
            # Sort by match score if requested
            if sort_by_score:
                formatted_results.sort(key=lambda x: x['match_score'], reverse=True)
            
            return formatted_results
            
        except Exception as e:
            raise ReportFormatterError(
                f"Failed to format match results: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    @staticmethod
    def format_analytics_data(
        analytics_data: Dict[str, Any],
        include_metadata: bool = True
    ) -> Dict[str, Any]:
        """
        Format analytics data for export.
        
        Args:
            analytics_data: Dictionary containing analytics information
            include_metadata: Whether to include metadata fields
            
        Returns:
            Formatted analytics data dictionary
            
        Raises:
            ReportFormatterError: If formatting fails
        """
        try:
            formatted = {}
            
            # Format top skills
            if 'top_skills' in analytics_data:
                formatted['top_skills'] = ReportFormatter._format_top_skills(
                    analytics_data['top_skills']
                )
            
            # Format skill trends
            if 'skill_trends' in analytics_data:
                formatted['skill_trends'] = ReportFormatter._format_skill_trends(
                    analytics_data['skill_trends']
                )
            
            # Format candidate statistics
            if 'candidate_stats' in analytics_data:
                formatted['candidate_stats'] = ReportFormatter._format_candidate_stats(
                    analytics_data['candidate_stats']
                )
            
            # Format match score distribution
            if 'match_distribution' in analytics_data:
                formatted['match_distribution'] = ReportFormatter._format_match_distribution(
                    analytics_data['match_distribution']
                )
            
            # Add metadata if requested
            if include_metadata:
                formatted['generated_at'] = ReportFormatter._format_timestamp(datetime.utcnow())
                formatted['report_type'] = 'analytics'
                
                # Include date range if provided
                if 'date_range' in analytics_data:
                    formatted['date_range'] = analytics_data['date_range']
            
            return formatted
            
        except Exception as e:
            raise ReportFormatterError(
                f"Failed to format analytics data: {str(e)}",
                details={'error_type': type(e).__name__}
            )
    
    @staticmethod
    def add_metadata(
        data: Dict[str, Any],
        title: Optional[str] = None,
        description: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Add metadata to report data.
        
        Args:
            data: The data dictionary to add metadata to
            title: Report title
            description: Report description
            **kwargs: Additional metadata fields
            
        Returns:
            Data dictionary with added metadata
        """
        metadata = {
            'generated_at': ReportFormatter._format_timestamp(datetime.utcnow()),
            'timestamp': datetime.utcnow().isoformat(),
        }
        
        if title:
            metadata['title'] = title
        
        if description:
            metadata['description'] = description
        
        # Add any additional metadata
        metadata.update(kwargs)
        
        # Add metadata to data
        result = data.copy()
        result['metadata'] = metadata
        
        return result
    
    @staticmethod
    def _format_skills(skills: List[Any]) -> List[Dict[str, Any]]:
        """
        Format a list of skills for export.
        
        Args:
            skills: List of Skill objects or dictionaries
            
        Returns:
            List of formatted skill dictionaries
        """
        formatted_skills = []
        
        for skill in skills:
            if hasattr(skill, '__dict__'):
                # It's an ORM object
                formatted_skills.append({
                    'name': getattr(skill, 'name', 'Unknown'),
                    'category': getattr(skill, 'category', 'N/A'),
                    'relevance_score': round(getattr(skill, 'relevance_score', 0), 3)
                })
            elif isinstance(skill, dict):
                # It's already a dictionary
                formatted_skills.append({
                    'name': skill.get('name', 'Unknown'),
                    'category': skill.get('category', 'N/A'),
                    'relevance_score': round(skill.get('relevance_score', 0), 3)
                })
            else:
                # It's a string or other type
                formatted_skills.append({
                    'name': str(skill),
                    'category': 'N/A',
                    'relevance_score': 0.0
                })
        
        return formatted_skills
    
    @staticmethod
    def _format_top_skills(top_skills: List[Any]) -> List[Dict[str, Any]]:
        """
        Format top skills data for export.
        
        Args:
            top_skills: List of skill frequency data
            
        Returns:
            List of formatted skill frequency dictionaries
        """
        formatted = []
        
        for skill in top_skills:
            if isinstance(skill, dict):
                formatted.append({
                    'skill_name': skill.get('skill_name', 'Unknown'),
                    'count': int(skill.get('count', 0)),
                    'percentage': round(skill.get('percentage', 0), 2)
                })
            elif hasattr(skill, '__dict__'):
                formatted.append({
                    'skill_name': getattr(skill, 'skill_name', 'Unknown'),
                    'count': int(getattr(skill, 'count', 0)),
                    'percentage': round(getattr(skill, 'percentage', 0), 2)
                })
        
        return formatted
    
    @staticmethod
    def _format_skill_trends(skill_trends: Dict[str, List[Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Format skill trends data for export.
        
        Args:
            skill_trends: Dictionary mapping skill names to trend data points
            
        Returns:
            Formatted skill trends dictionary
        """
        formatted = {}
        
        for skill_name, trend_points in skill_trends.items():
            formatted_points = []
            
            for point in trend_points:
                if isinstance(point, dict):
                    formatted_points.append({
                        'date': ReportFormatter._format_timestamp(point.get('date')),
                        'count': int(point.get('count', 0))
                    })
                elif hasattr(point, '__dict__'):
                    formatted_points.append({
                        'date': ReportFormatter._format_timestamp(getattr(point, 'date', None)),
                        'count': int(getattr(point, 'count', 0))
                    })
            
            formatted[skill_name] = formatted_points
        
        return formatted
    
    @staticmethod
    def _format_candidate_stats(stats: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format candidate statistics for export.
        
        Args:
            stats: Dictionary containing candidate statistics
            
        Returns:
            Formatted statistics dictionary
        """
        return {
            'total_resumes': int(stats.get('total_resumes', 0)),
            'total_matches': int(stats.get('total_matches', 0)),
            'average_match_score': round(stats.get('average_match_score', 0), 2),
            'unique_skills': int(stats.get('unique_skills', 0)),
            'avg_skills_per_resume': round(stats.get('avg_skills_per_resume', 0), 2),
            'total_jobs': int(stats.get('total_jobs', 0))
        }
    
    @staticmethod
    def _format_match_distribution(distribution: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format match score distribution for export.
        
        Args:
            distribution: List of distribution buckets
            
        Returns:
            Formatted distribution list
        """
        formatted = []
        
        for bucket in distribution:
            formatted.append({
                'range': bucket.get('range', 'N/A'),
                'count': int(bucket.get('count', 0)),
                'percentage': round(bucket.get('percentage', 0), 2)
            })
        
        return formatted
    
    @staticmethod
    def _format_timestamp(timestamp: Any) -> str:
        """
        Format a timestamp for display.
        
        Args:
            timestamp: datetime object, string, or None
            
        Returns:
            Formatted timestamp string
        """
        if timestamp is None:
            return 'N/A'
        
        if isinstance(timestamp, datetime):
            return timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')
        
        if isinstance(timestamp, str):
            try:
                # Try to parse and reformat
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
            except (ValueError, AttributeError):
                return timestamp
        
        return str(timestamp)
    
    @staticmethod
    def format_job_info(job: Any) -> Dict[str, Any]:
        """
        Format job description information for export.
        
        Args:
            job: JobDescription object or dictionary
            
        Returns:
            Formatted job information dictionary
        """
        if hasattr(job, '__dict__'):
            # It's an ORM object
            return {
                'id': getattr(job, 'id', None),
                'title': getattr(job, 'title', 'N/A'),
                'company': getattr(job, 'company', 'N/A'),
                'description': getattr(job, 'description', ''),
                'created_at': ReportFormatter._format_timestamp(getattr(job, 'created_at', None)),
                'version': getattr(job, 'version', 1)
            }
        elif isinstance(job, dict):
            # It's already a dictionary
            return {
                'id': job.get('id'),
                'title': job.get('title', 'N/A'),
                'company': job.get('company', 'N/A'),
                'description': job.get('description', ''),
                'created_at': ReportFormatter._format_timestamp(job.get('created_at')),
                'version': job.get('version', 1)
            }
        else:
            return {
                'id': None,
                'title': 'N/A',
                'company': 'N/A',
                'description': '',
                'created_at': 'N/A',
                'version': 1
            }
