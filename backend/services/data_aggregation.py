"""
Data aggregation functions for analytics and reporting.
Provides helper functions for statistical calculations, date range filtering, and data transformations.
"""

from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, extract
from collections import defaultdict
import statistics

from models.database import (
    MatchResult as MatchResultModel,
    Resume as ResumeModel,
    JobDescription as JobModel,
    Skill as SkillModel,
    resume_skills,
    job_skills,
    matched_skills
)


class DataAggregationError(Exception):
    """Custom exception for data aggregation errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


def calculate_skill_frequency(
    session: Session,
    source: str = 'all',
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_count: int = 1
) -> List[Dict]:
    """
    Calculate skill frequency across resumes, jobs, or both.
    
    This function performs SQL aggregation to count how many times each skill
    appears in the specified data source within the given date range.
    
    Args:
        session: SQLAlchemy database session
        source: Data source ('resumes', 'jobs', or 'all', default: 'all')
        category: Filter by skill category (optional)
        start_date: Filter by date >= start_date (optional)
        end_date: Filter by date <= end_date (optional)
        min_count: Minimum frequency count to include (default: 1)
        
    Returns:
        List of dictionaries with skill frequency data:
        [
            {
                'skill_id': str,
                'skill_name': str,
                'category': str,
                'count': int,
                'percentage': float
            },
            ...
        ]
        
    Raises:
        DataAggregationError: If query fails
    """
    try:
        if source == 'resumes':
            query = session.query(
                SkillModel.id,
                SkillModel.name,
                SkillModel.category,
                func.count(resume_skills.c.resume_id).label('count')
            ).join(
                resume_skills,
                SkillModel.id == resume_skills.c.skill_id
            )
            
            # Apply date filtering
            if start_date or end_date:
                query = query.join(
                    ResumeModel,
                    ResumeModel.id == resume_skills.c.resume_id
                )
                if start_date:
                    query = query.filter(ResumeModel.uploaded_at >= start_date)
                if end_date:
                    query = query.filter(ResumeModel.uploaded_at <= end_date)
            
        elif source == 'jobs':
            query = session.query(
                SkillModel.id,
                SkillModel.name,
                SkillModel.category,
                func.count(job_skills.c.job_id).label('count')
            ).join(
                job_skills,
                SkillModel.id == job_skills.c.skill_id
            )
            
            # Apply date filtering
            if start_date or end_date:
                query = query.join(
                    JobModel,
                    JobModel.id == job_skills.c.job_id
                )
                if start_date:
                    query = query.filter(JobModel.created_at >= start_date)
                if end_date:
                    query = query.filter(JobModel.created_at <= end_date)
        
        else:  # 'all'
            # Combine counts from both sources
            resume_counts = session.query(
                SkillModel.id,
                func.count(resume_skills.c.resume_id).label('resume_count')
            ).join(
                resume_skills,
                SkillModel.id == resume_skills.c.skill_id
            )
            
            if start_date or end_date:
                resume_counts = resume_counts.join(
                    ResumeModel,
                    ResumeModel.id == resume_skills.c.resume_id
                )
                if start_date:
                    resume_counts = resume_counts.filter(ResumeModel.uploaded_at >= start_date)
                if end_date:
                    resume_counts = resume_counts.filter(ResumeModel.uploaded_at <= end_date)
            
            resume_counts = resume_counts.group_by(SkillModel.id).subquery()
            
            job_counts = session.query(
                SkillModel.id,
                func.count(job_skills.c.job_id).label('job_count')
            ).join(
                job_skills,
                SkillModel.id == job_skills.c.skill_id
            )
            
            if start_date or end_date:
                job_counts = job_counts.join(
                    JobModel,
                    JobModel.id == job_skills.c.job_id
                )
                if start_date:
                    job_counts = job_counts.filter(JobModel.created_at >= start_date)
                if end_date:
                    job_counts = job_counts.filter(JobModel.created_at <= end_date)
            
            job_counts = job_counts.group_by(SkillModel.id).subquery()
            
            query = session.query(
                SkillModel.id,
                SkillModel.name,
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
        
        # Group by skill (if not already grouped)
        if source != 'all':
            query = query.group_by(
                SkillModel.id,
                SkillModel.name,
                SkillModel.category
            )
        
        # Apply minimum count filter
        if min_count > 1:
            query = query.having(func.count() >= min_count) if source != 'all' else query
        
        # Execute query
        results = query.all()
        
        # Calculate total for percentages
        total_count = sum(r.count for r in results) if results else 0
        
        # Format results
        return [
            {
                'skill_id': r.id,
                'skill_name': r.name,
                'category': r.category,
                'count': r.count,
                'percentage': round((r.count / total_count * 100), 2) if total_count > 0 else 0.0
            }
            for r in results
        ]
        
    except Exception as e:
        raise DataAggregationError(
            f"Failed to calculate skill frequency: {str(e)}",
            details={
                'error_type': type(e).__name__,
                'source': source,
                'category': category
            }
        )


def filter_by_date_range(
    query,
    date_column,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    """
    Apply date range filtering to a SQLAlchemy query.
    
    This is a helper function to consistently apply date range filters
    across different queries.
    
    Args:
        query: SQLAlchemy query object
        date_column: Column to filter on (e.g., MatchResultModel.created_at)
        start_date: Filter by date >= start_date (optional)
        end_date: Filter by date <= end_date (optional)
        
    Returns:
        Modified query with date filters applied
    """
    if start_date:
        query = query.filter(date_column >= start_date)
    
    if end_date:
        query = query.filter(date_column <= end_date)
    
    return query


def calculate_statistics(values: List[float]) -> Dict[str, float]:
    """
    Calculate statistical measures for a list of numeric values.
    
    Args:
        values: List of numeric values
        
    Returns:
        Dictionary with statistical measures:
        {
            'mean': float,
            'median': float,
            'mode': float (or None if no unique mode),
            'std_dev': float,
            'min': float,
            'max': float,
            'count': int
        }
    """
    if not values:
        return {
            'mean': 0.0,
            'median': 0.0,
            'mode': None,
            'std_dev': 0.0,
            'min': 0.0,
            'max': 0.0,
            'count': 0
        }
    
    result = {
        'mean': round(statistics.mean(values), 2),
        'median': round(statistics.median(values), 2),
        'min': round(min(values), 2),
        'max': round(max(values), 2),
        'count': len(values)
    }
    
    # Calculate mode (may not exist for continuous data)
    try:
        result['mode'] = round(statistics.mode(values), 2)
    except statistics.StatisticsError:
        result['mode'] = None
    
    # Calculate standard deviation (requires at least 2 values)
    if len(values) >= 2:
        result['std_dev'] = round(statistics.stdev(values), 2)
    else:
        result['std_dev'] = 0.0
    
    return result


def calculate_percentiles(values: List[float], percentiles: List[int] = [25, 50, 75]) -> Dict[int, float]:
    """
    Calculate percentiles for a list of numeric values.
    
    Args:
        values: List of numeric values
        percentiles: List of percentile values to calculate (default: [25, 50, 75])
        
    Returns:
        Dictionary mapping percentile to value:
        {
            25: 45.5,
            50: 67.2,
            75: 82.1
        }
    """
    if not values:
        return {p: 0.0 for p in percentiles}
    
    sorted_values = sorted(values)
    n = len(sorted_values)
    
    result = {}
    for p in percentiles:
        if p < 0 or p > 100:
            continue
        
        # Calculate index for percentile
        index = (p / 100) * (n - 1)
        lower_index = int(index)
        upper_index = min(lower_index + 1, n - 1)
        
        # Interpolate if needed
        if lower_index == upper_index:
            result[p] = round(sorted_values[lower_index], 2)
        else:
            fraction = index - lower_index
            lower_value = sorted_values[lower_index]
            upper_value = sorted_values[upper_index]
            result[p] = round(lower_value + fraction * (upper_value - lower_value), 2)
    
    return result


def group_by_time_period(
    session: Session,
    model,
    date_column,
    count_column,
    start_date: datetime,
    end_date: datetime,
    interval: str = 'week',
    filters: Optional[List] = None
) -> List[Dict]:
    """
    Group data by time periods (day, week, month).
    
    This function performs time-based aggregation for trend analysis.
    
    Args:
        session: SQLAlchemy database session
        model: SQLAlchemy model to query
        date_column: Column containing the date
        count_column: Column to count (or None to count rows)
        start_date: Start of date range
        end_date: End of date range
        interval: Time interval ('day', 'week', 'month', default: 'week')
        filters: Additional filters to apply (optional)
        
    Returns:
        List of dictionaries with time series data:
        [
            {'period': '2025-01-01', 'count': 15},
            {'period': '2025-01-08', 'count': 18},
            ...
        ]
        
    Raises:
        DataAggregationError: If query fails
    """
    try:
        # Determine date grouping based on interval
        if interval == 'day':
            date_trunc = func.date(date_column)
        elif interval == 'week':
            # Group by year and week number
            date_trunc = func.strftime('%Y-W%W', date_column)
        else:  # month
            date_trunc = func.strftime('%Y-%m', date_column)
        
        # Build query
        if count_column is not None:
            query = session.query(
                date_trunc.label('period'),
                func.count(count_column).label('count')
            )
        else:
            query = session.query(
                date_trunc.label('period'),
                func.count().label('count')
            )
        
        # Apply date range filter
        query = query.filter(
            date_column >= start_date,
            date_column <= end_date
        )
        
        # Apply additional filters
        if filters:
            query = query.filter(and_(*filters))
        
        # Group and order
        query = query.group_by('period').order_by('period')
        
        results = query.all()
        
        return [
            {'period': str(r.period), 'count': r.count}
            for r in results
        ]
        
    except Exception as e:
        raise DataAggregationError(
            f"Failed to group by time period: {str(e)}",
            details={
                'error_type': type(e).__name__,
                'interval': interval
            }
        )


def aggregate_by_category(
    session: Session,
    items: List[Any],
    category_field: str
) -> Dict[str, int]:
    """
    Aggregate items by category and count occurrences.
    
    Args:
        session: SQLAlchemy database session
        items: List of items to aggregate
        category_field: Name of the field containing the category
        
    Returns:
        Dictionary mapping category to count:
        {
            'technical': 45,
            'soft_skill': 12,
            'certification': 8
        }
    """
    category_counts = defaultdict(int)
    
    for item in items:
        category = getattr(item, category_field, None)
        if category:
            category_counts[category] += 1
    
    return dict(category_counts)


def calculate_distribution(
    values: List[float],
    bin_size: float = 10.0,
    min_value: float = 0.0,
    max_value: float = 100.0
) -> Dict[str, int]:
    """
    Calculate distribution of values across bins.
    
    Args:
        values: List of numeric values
        bin_size: Size of each bin (default: 10.0)
        min_value: Minimum value for bins (default: 0.0)
        max_value: Maximum value for bins (default: 100.0)
        
    Returns:
        Dictionary mapping bin ranges to counts:
        {
            '0-10': 5,
            '10-20': 12,
            '20-30': 18,
            ...
        }
    """
    # Initialize bins
    num_bins = int((max_value - min_value) / bin_size) + 1
    distribution = {}
    
    for i in range(num_bins):
        bin_start = min_value + (i * bin_size)
        bin_end = min(bin_start + bin_size, max_value)
        bin_label = f"{int(bin_start)}-{int(bin_end)}"
        distribution[bin_label] = 0
    
    # Count values in each bin
    for value in values:
        if value < min_value or value > max_value:
            continue
        
        bin_index = min(int((value - min_value) / bin_size), num_bins - 1)
        bin_start = min_value + (bin_index * bin_size)
        bin_end = min(bin_start + bin_size, max_value)
        bin_label = f"{int(bin_start)}-{int(bin_end)}"
        
        if bin_label in distribution:
            distribution[bin_label] += 1
    
    return distribution


def calculate_growth_rate(
    current_value: float,
    previous_value: float
) -> float:
    """
    Calculate percentage growth rate between two values.
    
    Args:
        current_value: Current period value
        previous_value: Previous period value
        
    Returns:
        Growth rate as percentage (e.g., 15.5 for 15.5% growth)
    """
    if previous_value == 0:
        return 0.0 if current_value == 0 else 100.0
    
    growth = ((current_value - previous_value) / previous_value) * 100
    return round(growth, 2)


def calculate_moving_average(
    values: List[float],
    window_size: int = 3
) -> List[float]:
    """
    Calculate moving average for a time series.
    
    Args:
        values: List of numeric values in time order
        window_size: Size of the moving window (default: 3)
        
    Returns:
        List of moving average values (same length as input)
    """
    if not values or window_size < 1:
        return values
    
    moving_avg = []
    
    for i in range(len(values)):
        # Determine window boundaries
        start_idx = max(0, i - window_size + 1)
        end_idx = i + 1
        
        # Calculate average for window
        window_values = values[start_idx:end_idx]
        avg = sum(window_values) / len(window_values)
        moving_avg.append(round(avg, 2))
    
    return moving_avg


def normalize_values(
    values: List[float],
    min_val: float = 0.0,
    max_val: float = 1.0
) -> List[float]:
    """
    Normalize values to a specified range.
    
    Args:
        values: List of numeric values
        min_val: Minimum value of output range (default: 0.0)
        max_val: Maximum value of output range (default: 1.0)
        
    Returns:
        List of normalized values
    """
    if not values:
        return values
    
    data_min = min(values)
    data_max = max(values)
    
    if data_max == data_min:
        # All values are the same
        return [min_val] * len(values)
    
    # Normalize to [min_val, max_val]
    normalized = []
    for value in values:
        norm_value = ((value - data_min) / (data_max - data_min)) * (max_val - min_val) + min_val
        normalized.append(round(norm_value, 4))
    
    return normalized


def get_date_range_presets(preset: str) -> Tuple[datetime, datetime]:
    """
    Get start and end dates for common date range presets.
    
    Args:
        preset: Preset name ('last_7_days', 'last_30_days', 'last_90_days',
                'this_month', 'last_month', 'this_year', 'last_year')
        
    Returns:
        Tuple of (start_date, end_date)
        
    Raises:
        ValueError: If preset is not recognized
    """
    now = datetime.utcnow()
    
    if preset == 'last_7_days':
        start_date = now - timedelta(days=7)
        end_date = now
    elif preset == 'last_30_days':
        start_date = now - timedelta(days=30)
        end_date = now
    elif preset == 'last_90_days':
        start_date = now - timedelta(days=90)
        end_date = now
    elif preset == 'this_month':
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif preset == 'last_month':
        # First day of current month
        first_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        # Last day of previous month
        end_date = first_of_month - timedelta(days=1)
        # First day of previous month
        start_date = end_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    elif preset == 'this_year':
        start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = now
    elif preset == 'last_year':
        end_date = now.replace(month=12, day=31, hour=23, minute=59, second=59, microsecond=999999)
        end_date = end_date.replace(year=now.year - 1)
        start_date = end_date.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        raise ValueError(f"Unknown date range preset: {preset}")
    
    return start_date, end_date
