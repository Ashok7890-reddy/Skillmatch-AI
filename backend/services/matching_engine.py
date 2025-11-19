"""
MatchingEngine class for orchestrating the complete resume-to-job matching pipeline.
Integrates document processing, skill extraction, embedding generation, and similarity calculation.
"""

from typing import List, Dict, Optional, Tuple, Callable
from dataclasses import dataclass, field
from datetime import datetime
from multiprocessing import Pool, cpu_count
from functools import partial

from .document_processor import DocumentProcessor, DocumentProcessingError
from .skill_extractor import SkillExtractor, ExtractedSkill
from .embedding_generator import EmbeddingGenerator, EmbeddingGenerationError
from .similarity_calculator import SimilarityCalculator, SimilarityCalculationError


class MatchingEngineError(Exception):
    """Custom exception for matching engine errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


@dataclass
class MatchResult:
    """
    Data structure representing the result of matching a resume to a job description.
    
    Attributes:
        resume_id: Unique identifier for the resume
        job_id: Unique identifier for the job description
        match_score: Overall match score (0-100)
        matched_skills: List of skills present in both resume and job
        missing_skills: List of skills required by job but missing from resume
        skill_overlap_percentage: Percentage of required skills that are matched
        qualification_level: Qualification assessment (Strong/Good/Moderate/Weak Match)
        semantic_similarity: Raw semantic similarity score (0-1)
        created_at: Timestamp when match was created
    """
    resume_id: str
    job_id: str
    match_score: float
    matched_skills: List[ExtractedSkill]
    missing_skills: List[ExtractedSkill]
    skill_overlap_percentage: float
    qualification_level: str
    semantic_similarity: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'resume_id': self.resume_id,
            'job_id': self.job_id,
            'match_score': self.match_score,
            'matched_skills': [skill.to_dict() for skill in self.matched_skills],
            'missing_skills': [skill.to_dict() for skill in self.missing_skills],
            'skill_overlap_percentage': self.skill_overlap_percentage,
            'qualification_level': self.qualification_level,
            'semantic_similarity': self.semantic_similarity,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class MatchingEngine:
    """
    Core matching engine that orchestrates the complete resume-to-job matching pipeline.
    
    This class integrates:
    - DocumentProcessor: For text extraction and preprocessing
    - SkillExtractor: For extracting and categorizing skills
    - EmbeddingGenerator: For generating semantic embeddings
    - SimilarityCalculator: For computing similarity scores
    
    The matching process:
    1. Process resume and job description documents
    2. Extract skills from both documents
    3. Generate semantic embeddings
    4. Calculate similarity scores
    5. Identify matched and missing skills
    6. Compute overall match score combining semantic and skill-based metrics
    7. Determine qualification level
    """
    
    def __init__(
        self,
        document_processor: Optional[DocumentProcessor] = None,
        skill_extractor: Optional[SkillExtractor] = None,
        embedding_generator: Optional[EmbeddingGenerator] = None,
        similarity_calculator: Optional[SimilarityCalculator] = None,
        semantic_weight: float = 0.6,
        skill_weight: float = 0.4
    ):
        """
        Initialize the MatchingEngine with required components.
        
        Args:
            document_processor: DocumentProcessor instance (creates default if None)
            skill_extractor: SkillExtractor instance (creates default if None)
            embedding_generator: EmbeddingGenerator instance (creates default if None)
            similarity_calculator: SimilarityCalculator instance (creates default if None)
            semantic_weight: Weight for semantic similarity in final score (default: 0.6)
            skill_weight: Weight for skill overlap in final score (default: 0.4)
        """
        # Initialize components with defaults if not provided
        self.document_processor = document_processor or DocumentProcessor()
        self.skill_extractor = skill_extractor or SkillExtractor()
        self.embedding_generator = embedding_generator or EmbeddingGenerator()
        self.similarity_calculator = similarity_calculator or SimilarityCalculator()
        
        # Weights for combining semantic and skill-based scores
        self.semantic_weight = semantic_weight
        self.skill_weight = skill_weight
        
        # Validate weights
        if not (0 <= semantic_weight <= 1 and 0 <= skill_weight <= 1):
            raise MatchingEngineError(
                "Weights must be between 0 and 1",
                details={'semantic_weight': semantic_weight, 'skill_weight': skill_weight}
            )
        
        total_weight = semantic_weight + skill_weight
        if abs(total_weight - 1.0) > 0.01:  # Allow small floating point errors
            raise MatchingEngineError(
                "Weights must sum to 1.0",
                details={'semantic_weight': semantic_weight, 'skill_weight': skill_weight, 'sum': total_weight}
            )
    
    def match_resume_to_job(
        self,
        resume_text: str,
        job_text: str,
        resume_id: Optional[str] = None,
        job_id: Optional[str] = None,
        resume_skills: Optional[List[ExtractedSkill]] = None,
        job_skills: Optional[List[ExtractedSkill]] = None
    ) -> MatchResult:
        """
        Match a resume to a job description and return detailed match results.
        
        This is the main method that orchestrates the complete matching pipeline:
        1. Preprocess texts (if not already processed)
        2. Extract skills (if not already extracted)
        3. Generate embeddings
        4. Calculate semantic similarity
        5. Identify matched and missing skills
        6. Compute overall match score
        7. Determine qualification level
        
        Args:
            resume_text: Resume text (raw or preprocessed)
            job_text: Job description text (raw or preprocessed)
            resume_id: Optional resume identifier
            job_id: Optional job identifier
            resume_skills: Optional pre-extracted resume skills
            job_skills: Optional pre-extracted job skills
            
        Returns:
            MatchResult object containing all match details
            
        Raises:
            MatchingEngineError: If matching process fails
        """
        try:
            # Validate inputs
            if not resume_text or not resume_text.strip():
                raise MatchingEngineError(
                    "Resume text is empty",
                    details={'resume_id': resume_id}
                )
            
            if not job_text or not job_text.strip():
                raise MatchingEngineError(
                    "Job description text is empty",
                    details={'job_id': job_id}
                )
            
            # Step 1: Extract skills if not provided
            if resume_skills is None:
                resume_skills = self.skill_extractor.extract_skills(resume_text)
            
            if job_skills is None:
                job_skills = self.skill_extractor.extract_skills(job_text)
            
            # Step 2: Generate embeddings for semantic similarity
            resume_embedding = self.embedding_generator.generate_embedding(resume_text)
            job_embedding = self.embedding_generator.generate_embedding(job_text)
            
            # Step 3: Calculate semantic similarity
            semantic_similarity = self.similarity_calculator.cosine_similarity(
                resume_embedding,
                job_embedding
            )
            
            # Step 4: Identify matched and missing skills
            matched_skills = self.identify_matched_skills(resume_skills, job_skills)
            missing_skills = self.identify_skill_gaps(resume_skills, job_skills)
            
            # Step 5: Calculate skill overlap percentage
            total_job_skills = len(job_skills)
            matched_count = len(matched_skills)
            skill_overlap_percentage = self.similarity_calculator.calculate_skill_overlap_percentage(
                matched_count,
                total_job_skills
            )
            
            # Step 6: Calculate overall match score
            match_score = self.similarity_calculator.combine_semantic_and_skill_scores(
                semantic_similarity,
                skill_overlap_percentage,
                self.semantic_weight,
                self.skill_weight
            )
            
            # Step 7: Determine qualification level
            qualification_level = self.similarity_calculator.get_qualification_level(match_score)
            
            # Create and return match result
            result = MatchResult(
                resume_id=resume_id or "unknown",
                job_id=job_id or "unknown",
                match_score=match_score,
                matched_skills=matched_skills,
                missing_skills=missing_skills,
                skill_overlap_percentage=skill_overlap_percentage,
                qualification_level=qualification_level,
                semantic_similarity=semantic_similarity,
                created_at=datetime.utcnow()
            )
            
            return result
            
        except (DocumentProcessingError, SkillExtractionError, 
                EmbeddingGenerationError, SimilarityCalculationError) as e:
            raise MatchingEngineError(
                f"Matching failed: {e.message}",
                details={
                    'error_type': type(e).__name__,
                    'resume_id': resume_id,
                    'job_id': job_id,
                    'original_details': getattr(e, 'details', {})
                }
            )
        except MatchingEngineError:
            raise
        except Exception as e:
            raise MatchingEngineError(
                f"Unexpected error during matching: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'resume_id': resume_id,
                    'job_id': job_id
                }
            )
    
    def identify_matched_skills(
        self,
        resume_skills: List[ExtractedSkill],
        job_skills: List[ExtractedSkill]
    ) -> List[ExtractedSkill]:
        """
        Identify skills that are present in both the resume and job description.
        
        Skills are matched based on their normalized names to handle variations
        and synonyms (e.g., "JS" matches "JavaScript").
        
        Args:
            resume_skills: List of skills extracted from resume
            job_skills: List of skills extracted from job description
            
        Returns:
            List of matched skills from the job description with relevance scores
        """
        if not resume_skills or not job_skills:
            return []
        
        # Create a set of normalized resume skill names for fast lookup
        resume_skill_names = {
            skill.normalized_name.lower() 
            for skill in resume_skills
        }
        
        # Find job skills that match resume skills
        matched = []
        for job_skill in job_skills:
            if job_skill.normalized_name.lower() in resume_skill_names:
                matched.append(job_skill)
        
        # Sort by confidence/relevance
        matched.sort(key=lambda s: (-s.confidence, s.name))
        
        return matched
    
    def identify_skill_gaps(
        self,
        resume_skills: List[ExtractedSkill],
        job_skills: List[ExtractedSkill]
    ) -> List[ExtractedSkill]:
        """
        Identify skills required by the job but missing from the resume.
        
        These are the skill gaps that the candidate would need to address
        to better match the job requirements.
        
        Args:
            resume_skills: List of skills extracted from resume
            job_skills: List of skills extracted from job description
            
        Returns:
            List of missing skills from the job description, sorted by importance
        """
        if not job_skills:
            return []
        
        if not resume_skills:
            # All job skills are missing
            return sorted(job_skills, key=lambda s: (-s.confidence, s.name))
        
        # Create a set of normalized resume skill names for fast lookup
        resume_skill_names = {
            skill.normalized_name.lower() 
            for skill in resume_skills
        }
        
        # Find job skills that are NOT in the resume
        missing = []
        for job_skill in job_skills:
            if job_skill.normalized_name.lower() not in resume_skill_names:
                missing.append(job_skill)
        
        # Sort by confidence/importance (higher confidence = more important)
        missing.sort(key=lambda s: (-s.confidence, s.name))
        
        return missing
    
    def get_match_summary(self, match_result: MatchResult) -> Dict:
        """
        Get a human-readable summary of the match result.
        
        Args:
            match_result: MatchResult object to summarize
            
        Returns:
            Dictionary with summary information
        """
        return {
            'match_score': match_result.match_score,
            'qualification_level': match_result.qualification_level,
            'skill_overlap_percentage': match_result.skill_overlap_percentage,
            'total_matched_skills': len(match_result.matched_skills),
            'total_missing_skills': len(match_result.missing_skills),
            'top_matched_skills': [
                skill.name for skill in match_result.matched_skills[:5]
            ],
            'top_missing_skills': [
                skill.name for skill in match_result.missing_skills[:5]
            ],
            'semantic_similarity': match_result.semantic_similarity,
            'created_at': match_result.created_at.isoformat() if match_result.created_at else None
        }
    
    def rank_candidates(
        self,
        resume_texts: List[Tuple[str, str]],  # List of (resume_id, resume_text)
        job_text: str,
        job_id: Optional[str] = None,
        job_skills: Optional[List[ExtractedSkill]] = None,
        use_parallel: bool = True,
        num_workers: Optional[int] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[MatchResult]:
        """
        Match multiple resumes against a single job description and rank by match score.
        
        This method processes multiple candidates efficiently using parallel processing
        when enabled. Results are sorted by match score in descending order.
        
        Args:
            resume_texts: List of tuples (resume_id, resume_text)
            job_text: Job description text
            job_id: Optional job identifier
            job_skills: Optional pre-extracted job skills (extracted once for efficiency)
            use_parallel: Whether to use parallel processing (default: True)
            num_workers: Number of worker processes (default: CPU count - 1)
            progress_callback: Optional callback function(current, total) for progress tracking
            
        Returns:
            List of MatchResult objects sorted by match_score (descending)
            
        Raises:
            MatchingEngineError: If batch matching fails
        """
        try:
            if not resume_texts:
                return []
            
            if not job_text or not job_text.strip():
                raise MatchingEngineError(
                    "Job description text is empty",
                    details={'job_id': job_id}
                )
            
            # Extract job skills once for all matches (efficiency optimization)
            if job_skills is None:
                job_skills = self.skill_extractor.extract_skills(job_text)
            
            # Generate job embedding once for all matches
            job_embedding = self.embedding_generator.generate_embedding(job_text)
            
            total_resumes = len(resume_texts)
            
            # Process resumes
            if use_parallel and total_resumes > 1:
                # Use parallel processing for better performance
                results = self._rank_candidates_parallel(
                    resume_texts,
                    job_text,
                    job_id,
                    job_skills,
                    job_embedding,
                    num_workers,
                    progress_callback
                )
            else:
                # Use sequential processing
                results = self._rank_candidates_sequential(
                    resume_texts,
                    job_text,
                    job_id,
                    job_skills,
                    progress_callback
                )
            
            # Sort by match score (descending)
            results.sort(key=lambda r: (-r.match_score, r.resume_id))
            
            return results
            
        except MatchingEngineError:
            raise
        except Exception as e:
            raise MatchingEngineError(
                f"Batch matching failed: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'num_resumes': len(resume_texts) if resume_texts else 0,
                    'job_id': job_id
                }
            )
    
    def _rank_candidates_sequential(
        self,
        resume_texts: List[Tuple[str, str]],
        job_text: str,
        job_id: Optional[str],
        job_skills: List[ExtractedSkill],
        progress_callback: Optional[Callable[[int, int], None]]
    ) -> List[MatchResult]:
        """
        Process resumes sequentially (non-parallel).
        
        Args:
            resume_texts: List of (resume_id, resume_text) tuples
            job_text: Job description text
            job_id: Job identifier
            job_skills: Pre-extracted job skills
            progress_callback: Optional progress callback
            
        Returns:
            List of MatchResult objects
        """
        results = []
        total = len(resume_texts)
        
        for idx, (resume_id, resume_text) in enumerate(resume_texts, 1):
            try:
                # Match resume to job
                result = self.match_resume_to_job(
                    resume_text=resume_text,
                    job_text=job_text,
                    resume_id=resume_id,
                    job_id=job_id,
                    job_skills=job_skills
                )
                results.append(result)
                
                # Report progress
                if progress_callback:
                    progress_callback(idx, total)
                    
            except Exception as e:
                # Log error but continue processing other resumes
                print(f"Warning: Failed to match resume {resume_id}: {str(e)}")
                continue
        
        return results
    
    def _rank_candidates_parallel(
        self,
        resume_texts: List[Tuple[str, str]],
        job_text: str,
        job_id: Optional[str],
        job_skills: List[ExtractedSkill],
        job_embedding,
        num_workers: Optional[int],
        progress_callback: Optional[Callable[[int, int], None]]
    ) -> List[MatchResult]:
        """
        Process resumes in parallel using multiprocessing.
        
        Args:
            resume_texts: List of (resume_id, resume_text) tuples
            job_text: Job description text
            job_id: Job identifier
            job_skills: Pre-extracted job skills
            job_embedding: Pre-computed job embedding
            num_workers: Number of worker processes
            progress_callback: Optional progress callback
            
        Returns:
            List of MatchResult objects
        """
        # Determine number of workers
        if num_workers is None:
            num_workers = max(1, cpu_count() - 1)
        
        # Limit workers to reasonable number
        num_workers = min(num_workers, len(resume_texts), cpu_count())
        
        results = []
        total = len(resume_texts)
        processed = 0
        
        # Create a partial function with fixed arguments
        match_func = partial(
            _match_resume_worker,
            job_text=job_text,
            job_id=job_id,
            job_skills=job_skills,
            semantic_weight=self.semantic_weight,
            skill_weight=self.skill_weight
        )
        
        # Use multiprocessing pool
        try:
            with Pool(processes=num_workers) as pool:
                # Process resumes in parallel
                for result in pool.imap_unordered(match_func, resume_texts):
                    if result is not None:
                        results.append(result)
                    
                    processed += 1
                    
                    # Report progress
                    if progress_callback:
                        progress_callback(processed, total)
        except Exception as e:
            # Fall back to sequential processing if parallel fails
            print(f"Warning: Parallel processing failed, falling back to sequential: {str(e)}")
            return self._rank_candidates_sequential(
                resume_texts,
                job_text,
                job_id,
                job_skills,
                progress_callback
            )
        
        return results


def _match_resume_worker(
    resume_data: Tuple[str, str],
    job_text: str,
    job_id: Optional[str],
    job_skills: List[ExtractedSkill],
    semantic_weight: float,
    skill_weight: float
) -> Optional[MatchResult]:
    """
    Worker function for parallel resume matching.
    
    This function is defined at module level to be picklable for multiprocessing.
    
    Args:
        resume_data: Tuple of (resume_id, resume_text)
        job_text: Job description text
        job_id: Job identifier
        job_skills: Pre-extracted job skills
        semantic_weight: Weight for semantic similarity
        skill_weight: Weight for skill overlap
        
    Returns:
        MatchResult object or None if matching fails
    """
    resume_id, resume_text = resume_data
    
    try:
        # Create a new MatchingEngine instance for this worker
        # (each process needs its own instance)
        engine = MatchingEngine(
            semantic_weight=semantic_weight,
            skill_weight=skill_weight
        )
        
        # Match resume to job
        result = engine.match_resume_to_job(
            resume_text=resume_text,
            job_text=job_text,
            resume_id=resume_id,
            job_id=job_id,
            job_skills=job_skills
        )
        
        return result
        
    except Exception as e:
        # Log error but don't crash the worker
        print(f"Warning: Worker failed to match resume {resume_id}: {str(e)}")
        return None
