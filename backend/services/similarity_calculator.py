"""
SimilarityCalculator class for computing similarity scores between text embeddings.
Provides various similarity metrics and weighted scoring methods.
"""

from typing import List, Dict, Optional, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity as sklearn_cosine_similarity


class SimilarityCalculationError(Exception):
    """Custom exception for similarity calculation errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class SimilarityCalculator:
    """
    Calculates similarity scores between text embeddings using various metrics.
    
    Features:
    - Cosine similarity calculation
    - Match score computation (0-100 scale)
    - Skill relevance scoring
    - Weighted similarity combining multiple features
    """
    
    def __init__(self):
        """Initialize the SimilarityCalculator."""
        pass
    
    def cosine_similarity(
        self,
        vec1: np.ndarray,
        vec2: np.ndarray
    ) -> float:
        """
        Calculate cosine similarity between two vectors.
        
        Cosine similarity measures the cosine of the angle between two vectors,
        ranging from -1 (opposite) to 1 (identical). For text embeddings, values
        are typically between 0 and 1.
        
        Args:
            vec1: First embedding vector
            vec2: Second embedding vector
            
        Returns:
            Cosine similarity score between -1 and 1
            
        Raises:
            SimilarityCalculationError: If vectors are invalid or incompatible
        """
        # Validate inputs
        if vec1 is None or vec2 is None:
            raise SimilarityCalculationError(
                "Input vectors cannot be None",
                details={'vec1_is_none': vec1 is None, 'vec2_is_none': vec2 is None}
            )
        
        # Convert to numpy arrays if needed
        vec1 = np.asarray(vec1)
        vec2 = np.asarray(vec2)
        
        # Check dimensions
        if vec1.ndim == 0 or vec2.ndim == 0:
            raise SimilarityCalculationError(
                "Input vectors must have at least one dimension",
                details={'vec1_shape': vec1.shape, 'vec2_shape': vec2.shape}
            )
        
        # Flatten if needed
        vec1 = vec1.flatten()
        vec2 = vec2.flatten()
        
        # Check if dimensions match
        if vec1.shape[0] != vec2.shape[0]:
            raise SimilarityCalculationError(
                "Vector dimensions must match",
                details={'vec1_dim': vec1.shape[0], 'vec2_dim': vec2.shape[0]}
            )
        
        # Check for zero vectors
        vec1_norm = np.linalg.norm(vec1)
        vec2_norm = np.linalg.norm(vec2)
        
        if vec1_norm == 0 or vec2_norm == 0:
            raise SimilarityCalculationError(
                "Cannot calculate similarity for zero vectors",
                details={'vec1_norm': vec1_norm, 'vec2_norm': vec2_norm}
            )
        
        try:
            # Calculate cosine similarity
            # Using sklearn for consistency and numerical stability
            similarity = sklearn_cosine_similarity(
                vec1.reshape(1, -1),
                vec2.reshape(1, -1)
            )[0, 0]
            
            return float(similarity)
            
        except Exception as e:
            raise SimilarityCalculationError(
                f"Failed to calculate cosine similarity: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'vec1_shape': vec1.shape,
                    'vec2_shape': vec2.shape
                }
            )
    
    def calculate_match_score(
        self,
        resume_embedding: np.ndarray,
        job_embedding: np.ndarray,
        min_score: float = 0.0,
        max_score: float = 100.0
    ) -> float:
        """
        Calculate match score between resume and job embeddings on a 0-100 scale.
        
        This method converts cosine similarity (typically 0-1) to a percentage score
        that's more intuitive for users.
        
        Args:
            resume_embedding: Embedding vector for the resume
            job_embedding: Embedding vector for the job description
            min_score: Minimum score value (default: 0.0)
            max_score: Maximum score value (default: 100.0)
            
        Returns:
            Match score between min_score and max_score (typically 0-100)
            
        Raises:
            SimilarityCalculationError: If score calculation fails
        """
        try:
            # Calculate cosine similarity
            similarity = self.cosine_similarity(resume_embedding, job_embedding)
            
            # Convert to 0-100 scale
            # Cosine similarity is typically between 0 and 1 for text embeddings
            # We normalize it to the desired range
            
            # Ensure similarity is in valid range
            similarity = max(0.0, min(1.0, similarity))
            
            # Scale to desired range
            score = min_score + (similarity * (max_score - min_score))
            
            # Round to 2 decimal places
            score = round(score, 2)
            
            return score
            
        except SimilarityCalculationError:
            raise
        except Exception as e:
            raise SimilarityCalculationError(
                f"Failed to calculate match score: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'min_score': min_score,
                    'max_score': max_score
                }
            )
    
    def compute_skill_relevance(
        self,
        skill: str,
        job_description: str,
        skill_embedding: Optional[np.ndarray] = None,
        job_embedding: Optional[np.ndarray] = None,
        embedding_generator = None
    ) -> float:
        """
        Compute relevance score for an individual skill against a job description.
        
        This method calculates how relevant a specific skill is to a job by comparing
        their embeddings. Higher scores indicate the skill is more important for the job.
        
        Args:
            skill: Skill name or description
            job_description: Job description text
            skill_embedding: Pre-computed embedding for the skill (optional)
            job_embedding: Pre-computed embedding for the job (optional)
            embedding_generator: EmbeddingGenerator instance to generate embeddings if not provided
            
        Returns:
            Relevance score between 0 and 1
            
        Raises:
            SimilarityCalculationError: If relevance calculation fails
        """
        try:
            # Generate embeddings if not provided
            if skill_embedding is None or job_embedding is None:
                if embedding_generator is None:
                    raise SimilarityCalculationError(
                        "Either embeddings or embedding_generator must be provided",
                        details={
                            'skill_embedding_provided': skill_embedding is not None,
                            'job_embedding_provided': job_embedding is not None
                        }
                    )
                
                if skill_embedding is None:
                    skill_embedding = embedding_generator.generate_embedding(skill)
                
                if job_embedding is None:
                    job_embedding = embedding_generator.generate_embedding(job_description)
            
            # Calculate cosine similarity
            relevance = self.cosine_similarity(skill_embedding, job_embedding)
            
            # Ensure relevance is between 0 and 1
            relevance = max(0.0, min(1.0, relevance))
            
            # Round to 3 decimal places
            relevance = round(relevance, 3)
            
            return relevance
            
        except SimilarityCalculationError:
            raise
        except Exception as e:
            raise SimilarityCalculationError(
                f"Failed to compute skill relevance: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'skill': skill[:50] if skill else None,  # Truncate for logging
                    'has_skill_embedding': skill_embedding is not None,
                    'has_job_embedding': job_embedding is not None
                }
            )
    
    def calculate_weighted_similarity(
        self,
        embeddings_and_weights: List[Tuple[np.ndarray, np.ndarray, float]],
        normalize: bool = True
    ) -> float:
        """
        Calculate weighted similarity combining multiple feature pairs.
        
        This method allows combining different types of features (e.g., semantic embeddings,
        TF-IDF features, skill-based features) with different weights to produce a final score.
        
        Args:
            embeddings_and_weights: List of tuples (vec1, vec2, weight) where:
                - vec1: First embedding vector
                - vec2: Second embedding vector
                - weight: Weight for this feature pair (higher = more important)
            normalize: Whether to normalize weights to sum to 1.0
            
        Returns:
            Weighted similarity score between 0 and 1
            
        Raises:
            SimilarityCalculationError: If weighted calculation fails
        """
        if not embeddings_and_weights:
            raise SimilarityCalculationError(
                "No embeddings provided for weighted similarity",
                details={'num_pairs': 0}
            )
        
        try:
            similarities = []
            weights = []
            
            # Calculate similarity for each feature pair
            for vec1, vec2, weight in embeddings_and_weights:
                if weight <= 0:
                    continue  # Skip features with zero or negative weight
                
                similarity = self.cosine_similarity(vec1, vec2)
                similarities.append(similarity)
                weights.append(weight)
            
            if not similarities:
                raise SimilarityCalculationError(
                    "No valid feature pairs with positive weights",
                    details={'num_pairs': len(embeddings_and_weights)}
                )
            
            # Convert to numpy arrays
            similarities = np.array(similarities)
            weights = np.array(weights)
            
            # Normalize weights if requested
            if normalize:
                weights = weights / weights.sum()
            
            # Calculate weighted average
            weighted_sim = np.dot(similarities, weights)
            
            # Ensure result is between 0 and 1
            weighted_sim = max(0.0, min(1.0, weighted_sim))
            
            # Round to 3 decimal places
            weighted_sim = round(weighted_sim, 3)
            
            return float(weighted_sim)
            
        except SimilarityCalculationError:
            raise
        except Exception as e:
            raise SimilarityCalculationError(
                f"Failed to calculate weighted similarity: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'num_pairs': len(embeddings_and_weights),
                    'normalize': normalize
                }
            )
    
    def calculate_batch_similarities(
        self,
        vec1: np.ndarray,
        vec_list: List[np.ndarray]
    ) -> List[float]:
        """
        Calculate cosine similarity between one vector and a list of vectors efficiently.
        
        Useful for ranking multiple candidates against a single job description.
        
        Args:
            vec1: Reference vector (e.g., job description embedding)
            vec_list: List of vectors to compare against (e.g., resume embeddings)
            
        Returns:
            List of similarity scores
            
        Raises:
            SimilarityCalculationError: If batch calculation fails
        """
        if not vec_list:
            return []
        
        try:
            # Convert to numpy arrays
            vec1 = np.asarray(vec1).flatten()
            
            # Stack vectors into a matrix
            vec_matrix = np.vstack([np.asarray(v).flatten() for v in vec_list])
            
            # Calculate similarities using sklearn (optimized for batch operations)
            similarities = sklearn_cosine_similarity(
                vec1.reshape(1, -1),
                vec_matrix
            )[0]
            
            # Convert to list and round
            return [round(float(sim), 3) for sim in similarities]
            
        except Exception as e:
            raise SimilarityCalculationError(
                f"Failed to calculate batch similarities: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'vec1_shape': vec1.shape if hasattr(vec1, 'shape') else None,
                    'num_vectors': len(vec_list)
                }
            )
    
    def get_qualification_level(self, match_score: float) -> str:
        """
        Determine qualification level based on match score.
        
        Args:
            match_score: Match score (typically 0-100)
            
        Returns:
            Qualification level string: "Strong Match", "Good Match", 
            "Moderate Match", or "Weak Match"
        """
        if match_score >= 80:
            return "Strong Match"
        elif match_score >= 60:
            return "Good Match"
        elif match_score >= 40:
            return "Moderate Match"
        else:
            return "Weak Match"
    
    def calculate_skill_overlap_percentage(
        self,
        matched_skills_count: int,
        total_required_skills: int
    ) -> float:
        """
        Calculate the percentage of required skills that are matched.
        
        Args:
            matched_skills_count: Number of skills matched
            total_required_skills: Total number of required skills
            
        Returns:
            Percentage of skills matched (0-100)
        """
        if total_required_skills == 0:
            return 0.0
        
        percentage = (matched_skills_count / total_required_skills) * 100
        return round(percentage, 2)
    
    def combine_semantic_and_skill_scores(
        self,
        semantic_similarity: float,
        skill_overlap_percentage: float,
        semantic_weight: float = 0.6,
        skill_weight: float = 0.4
    ) -> float:
        """
        Combine semantic similarity and skill overlap into a final match score.
        
        This provides a balanced score that considers both the overall semantic
        meaning and specific skill matches.
        
        Args:
            semantic_similarity: Cosine similarity between embeddings (0-1)
            skill_overlap_percentage: Percentage of skills matched (0-100)
            semantic_weight: Weight for semantic similarity (default: 0.6)
            skill_weight: Weight for skill overlap (default: 0.4)
            
        Returns:
            Combined match score (0-100)
        """
        # Normalize skill overlap to 0-1 scale
        skill_overlap_normalized = skill_overlap_percentage / 100.0
        
        # Calculate weighted average
        combined_score = (
            semantic_similarity * semantic_weight +
            skill_overlap_normalized * skill_weight
        )
        
        # Convert to 0-100 scale
        final_score = combined_score * 100
        
        return round(final_score, 2)
