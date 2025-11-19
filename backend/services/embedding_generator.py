"""
EmbeddingGenerator class for generating text embeddings using transformer models and TF-IDF.
Provides caching mechanism for improved performance.
"""

from typing import List, Optional, Union, Dict
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
import hashlib
import pickle
import os
from pathlib import Path


class EmbeddingGenerationError(Exception):
    """Custom exception for embedding generation errors."""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class EmbeddingGenerator:
    """
    Generates text embeddings using sentence-transformers (BERT-based models)
    and TF-IDF as an alternative approach.
    
    Features:
    - Transformer-based embeddings (BERT, MiniLM, etc.)
    - TF-IDF feature generation
    - Batch processing for multiple texts
    - Caching mechanism for generated embeddings
    """
    
    def __init__(
        self,
        model_name: str = 'all-MiniLM-L6-v2',
        cache_dir: Optional[str] = None,
        enable_cache: bool = True
    ):
        """
        Initialize the EmbeddingGenerator.
        
        Args:
            model_name: Name of the sentence-transformers model to use.
                       Popular options:
                       - 'all-MiniLM-L6-v2' (fast, good quality, 384 dimensions)
                       - 'all-mpnet-base-v2' (best quality, 768 dimensions)
                       - 'paraphrase-MiniLM-L6-v2' (fast, paraphrase detection)
            cache_dir: Directory to store cached embeddings. If None, uses './cache/embeddings'
            enable_cache: Whether to enable caching of embeddings
            
        Raises:
            EmbeddingGenerationError: If model cannot be loaded
        """
        self.model_name = model_name
        self.enable_cache = enable_cache
        
        # Set up cache directory
        if cache_dir is None:
            cache_dir = os.path.join(os.path.dirname(__file__), '..', 'cache', 'embeddings')
        self.cache_dir = Path(cache_dir)
        
        if self.enable_cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize transformer model
        try:
            self.model = SentenceTransformer(model_name)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
        except Exception as e:
            raise EmbeddingGenerationError(
                f"Failed to load sentence-transformers model '{model_name}'",
                details={'error': str(e), 'model_name': model_name}
            )
        
        # TF-IDF vectorizer (initialized on first use)
        self.tfidf_vectorizer: Optional[TfidfVectorizer] = None
        self._tfidf_fitted = False
    
    def generate_embedding(self, text: str, use_cache: bool = True) -> np.ndarray:
        """
        Generate embedding for a single text using the transformer model.
        
        Args:
            text: Input text to generate embedding for
            use_cache: Whether to use cached embedding if available
            
        Returns:
            Numpy array containing the embedding vector
            
        Raises:
            EmbeddingGenerationError: If embedding generation fails
        """
        if not text or not text.strip():
            raise EmbeddingGenerationError(
                "Input text is empty",
                details={'text_length': len(text) if text else 0}
            )
        
        # Check cache first
        if self.enable_cache and use_cache:
            cached_embedding = self._get_cached_embedding(text)
            if cached_embedding is not None:
                return cached_embedding
        
        try:
            # Generate embedding using transformer model
            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                show_progress_bar=False
            )
            
            # Cache the embedding
            if self.enable_cache:
                self._cache_embedding(text, embedding)
            
            return embedding
            
        except Exception as e:
            raise EmbeddingGenerationError(
                f"Failed to generate embedding: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'text_length': len(text),
                    'model_name': self.model_name
                }
            )
    
    def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        use_cache: bool = True
    ) -> List[np.ndarray]:
        """
        Generate embeddings for multiple texts efficiently using batch processing.
        
        Args:
            texts: List of input texts to generate embeddings for
            batch_size: Number of texts to process in each batch
            use_cache: Whether to use cached embeddings if available
            
        Returns:
            List of numpy arrays containing embedding vectors
            
        Raises:
            EmbeddingGenerationError: If batch embedding generation fails
        """
        if not texts:
            return []
        
        # Filter out empty texts
        valid_texts = [(i, text) for i, text in enumerate(texts) if text and text.strip()]
        if not valid_texts:
            raise EmbeddingGenerationError(
                "All input texts are empty",
                details={'total_texts': len(texts)}
            )
        
        embeddings = [None] * len(texts)
        texts_to_generate = []
        indices_to_generate = []
        
        # Check cache for each text
        if self.enable_cache and use_cache:
            for idx, text in valid_texts:
                cached_embedding = self._get_cached_embedding(text)
                if cached_embedding is not None:
                    embeddings[idx] = cached_embedding
                else:
                    texts_to_generate.append(text)
                    indices_to_generate.append(idx)
        else:
            texts_to_generate = [text for _, text in valid_texts]
            indices_to_generate = [idx for idx, _ in valid_texts]
        
        # Generate embeddings for uncached texts
        if texts_to_generate:
            try:
                generated_embeddings = self.model.encode(
                    texts_to_generate,
                    batch_size=batch_size,
                    convert_to_numpy=True,
                    show_progress_bar=False
                )
                
                # Store generated embeddings and cache them
                for idx, text, embedding in zip(indices_to_generate, texts_to_generate, generated_embeddings):
                    embeddings[idx] = embedding
                    if self.enable_cache:
                        self._cache_embedding(text, embedding)
                        
            except Exception as e:
                raise EmbeddingGenerationError(
                    f"Failed to generate batch embeddings: {str(e)}",
                    details={
                        'error_type': type(e).__name__,
                        'num_texts': len(texts_to_generate),
                        'batch_size': batch_size,
                        'model_name': self.model_name
                    }
                )
        
        return embeddings
    
    def generate_tfidf_features(
        self,
        texts: Union[str, List[str]],
        max_features: int = 5000,
        fit: bool = False
    ) -> np.ndarray:
        """
        Generate TF-IDF feature vectors as an alternative to transformer embeddings.
        
        TF-IDF is faster and works well for keyword-based matching, though it doesn't
        capture semantic meaning as well as transformer models.
        
        Args:
            texts: Single text or list of texts to generate features for
            max_features: Maximum number of features (vocabulary size)
            fit: Whether to fit the vectorizer on these texts (required for first use)
            
        Returns:
            Numpy array of TF-IDF features (sparse matrix converted to dense)
            
        Raises:
            EmbeddingGenerationError: If TF-IDF generation fails
        """
        # Convert single text to list
        if isinstance(texts, str):
            texts = [texts]
        
        if not texts:
            raise EmbeddingGenerationError(
                "No texts provided for TF-IDF generation",
                details={'texts_count': 0}
            )
        
        try:
            # Initialize vectorizer if needed
            if self.tfidf_vectorizer is None or fit:
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=max_features,
                    stop_words='english',
                    ngram_range=(1, 2),  # Unigrams and bigrams
                    min_df=1,
                    max_df=0.95
                )
                tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
                self._tfidf_fitted = True
            else:
                if not self._tfidf_fitted:
                    raise EmbeddingGenerationError(
                        "TF-IDF vectorizer not fitted. Call with fit=True first.",
                        details={'fitted': self._tfidf_fitted}
                    )
                tfidf_matrix = self.tfidf_vectorizer.transform(texts)
            
            # Convert sparse matrix to dense numpy array
            return tfidf_matrix.toarray()
            
        except EmbeddingGenerationError:
            raise
        except Exception as e:
            raise EmbeddingGenerationError(
                f"Failed to generate TF-IDF features: {str(e)}",
                details={
                    'error_type': type(e).__name__,
                    'num_texts': len(texts),
                    'max_features': max_features
                }
            )
    
    def _get_cache_key(self, text: str) -> str:
        """
        Generate a cache key for a text using SHA-256 hash.
        
        Args:
            text: Input text
            
        Returns:
            Hexadecimal hash string
        """
        # Include model name in hash to avoid conflicts between different models
        cache_string = f"{self.model_name}:{text}"
        return hashlib.sha256(cache_string.encode('utf-8')).hexdigest()
    
    def _get_cached_embedding(self, text: str) -> Optional[np.ndarray]:
        """
        Retrieve cached embedding for a text if it exists.
        
        Args:
            text: Input text
            
        Returns:
            Cached embedding array or None if not found
        """
        if not self.enable_cache:
            return None
        
        cache_key = self._get_cache_key(text)
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                # If cache is corrupted, ignore and regenerate
                return None
        
        return None
    
    def _cache_embedding(self, text: str, embedding: np.ndarray) -> None:
        """
        Cache an embedding for future use.
        
        Args:
            text: Input text
            embedding: Generated embedding array
        """
        if not self.enable_cache:
            return
        
        cache_key = self._get_cache_key(text)
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(embedding, f)
        except Exception:
            # If caching fails, continue without caching
            pass
    
    def clear_cache(self) -> int:
        """
        Clear all cached embeddings.
        
        Returns:
            Number of cache files deleted
        """
        if not self.enable_cache or not self.cache_dir.exists():
            return 0
        
        count = 0
        for cache_file in self.cache_dir.glob("*.pkl"):
            try:
                cache_file.unlink()
                count += 1
            except Exception:
                pass
        
        return count
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings produced by the transformer model.
        
        Returns:
            Embedding dimension (e.g., 384 for MiniLM, 768 for BERT)
        """
        return self.embedding_dim
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_name': self.model_name,
            'embedding_dimension': self.embedding_dim,
            'cache_enabled': self.enable_cache,
            'cache_dir': str(self.cache_dir) if self.enable_cache else None,
            'tfidf_fitted': self._tfidf_fitted
        }
