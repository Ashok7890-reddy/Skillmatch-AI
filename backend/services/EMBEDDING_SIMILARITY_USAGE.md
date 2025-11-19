# Embedding Generation and Similarity Calculation Usage Guide

This guide explains how to use the `EmbeddingGenerator` and `SimilarityCalculator` classes for text matching in SkillMatch AI.

## Overview

The embedding and similarity calculation system consists of two main components:

1. **EmbeddingGenerator**: Converts text into numerical vectors (embeddings) using transformer models
2. **SimilarityCalculator**: Computes similarity scores between embeddings to measure text similarity

## EmbeddingGenerator

### Basic Usage

```python
from services import EmbeddingGenerator

# Initialize with default model (all-MiniLM-L6-v2)
generator = EmbeddingGenerator()

# Generate embedding for a single text
text = "Python developer with machine learning experience"
embedding = generator.generate_embedding(text)
print(f"Embedding shape: {embedding.shape}")  # (384,)
```

### Batch Processing

```python
# Generate embeddings for multiple texts efficiently
texts = [
    "Senior software engineer with React expertise",
    "Data scientist specializing in NLP",
    "Full-stack developer with Python and JavaScript"
]

embeddings = generator.generate_embeddings_batch(texts, batch_size=32)
print(f"Generated {len(embeddings)} embeddings")
```

### TF-IDF Features (Alternative Approach)

```python
# Generate TF-IDF features instead of transformer embeddings
# Faster but less semantic understanding
tfidf_features = generator.generate_tfidf_features(texts, fit=True)
print(f"TF-IDF shape: {tfidf_features.shape}")
```

### Caching

Embeddings are automatically cached to improve performance:

```python
# First call generates and caches the embedding
embedding1 = generator.generate_embedding(text)

# Second call retrieves from cache (much faster)
embedding2 = generator.generate_embedding(text)

# Clear cache if needed
count = generator.clear_cache()
print(f"Cleared {count} cached embeddings")
```

### Model Selection

Different models offer different trade-offs:

```python
# Fast and efficient (384 dimensions)
generator = EmbeddingGenerator(model_name='all-MiniLM-L6-v2')

# Best quality (768 dimensions, slower)
generator = EmbeddingGenerator(model_name='all-mpnet-base-v2')

# Optimized for paraphrase detection
generator = EmbeddingGenerator(model_name='paraphrase-MiniLM-L6-v2')
```

## SimilarityCalculator

### Basic Similarity Calculation

```python
from services import SimilarityCalculator

calculator = SimilarityCalculator()

# Calculate cosine similarity between two embeddings
similarity = calculator.cosine_similarity(embedding1, embedding2)
print(f"Similarity: {similarity:.3f}")  # Range: -1 to 1
```

### Match Score (0-100 Scale)

```python
# Convert similarity to a 0-100 match score
match_score = calculator.calculate_match_score(resume_embedding, job_embedding)
print(f"Match Score: {match_score:.2f}/100")

# Get qualification level
qual_level = calculator.get_qualification_level(match_score)
print(f"Qualification: {qual_level}")  # Strong/Good/Moderate/Weak Match
```

### Skill Relevance

```python
# Calculate how relevant a skill is to a job description
relevance = calculator.compute_skill_relevance(
    skill="Python programming",
    job_description="Looking for a Python developer with ML experience",
    embedding_generator=generator
)
print(f"Skill relevance: {relevance:.3f}")  # Range: 0 to 1
```

### Batch Similarity

```python
# Compare one embedding against multiple embeddings efficiently
job_embedding = generator.generate_embedding(job_description)
candidate_embeddings = generator.generate_embeddings_batch(resumes)

similarities = calculator.calculate_batch_similarities(
    job_embedding,
    candidate_embeddings
)

# Rank candidates by similarity
ranked = sorted(zip(similarities, resumes), reverse=True)
```

### Weighted Similarity

Combine multiple features with different weights:

```python
# Combine semantic embeddings with TF-IDF features
weighted_pairs = [
    (semantic_emb1, semantic_emb2, 0.7),  # 70% weight on semantics
    (tfidf_emb1, tfidf_emb2, 0.3)         # 30% weight on keywords
]

weighted_score = calculator.calculate_weighted_similarity(weighted_pairs)
```

### Combined Scoring

Combine semantic similarity with skill overlap:

```python
# Calculate semantic similarity
semantic_sim = calculator.cosine_similarity(resume_emb, job_emb)

# Calculate skill overlap percentage
skill_overlap = calculator.calculate_skill_overlap_percentage(
    matched_skills_count=8,
    total_required_skills=10
)

# Combine both scores
final_score = calculator.combine_semantic_and_skill_scores(
    semantic_similarity=semantic_sim,
    skill_overlap_percentage=skill_overlap,
    semantic_weight=0.6,  # 60% weight on semantic meaning
    skill_weight=0.4      # 40% weight on specific skills
)
print(f"Final Match Score: {final_score:.2f}/100")
```

## Complete Resume-Job Matching Example

```python
from services import EmbeddingGenerator, SimilarityCalculator

# Initialize components
generator = EmbeddingGenerator(model_name='all-MiniLM-L6-v2')
calculator = SimilarityCalculator()

# Sample data
resume_text = """
Senior Python Developer with 7 years of experience.
Expertise in Django, Flask, machine learning, and NLP.
Proficient in PostgreSQL, Docker, and AWS.
"""

job_text = """
Looking for a Python Developer with ML experience.
Requirements: 5+ years Python, NLP knowledge, cloud platforms.
Nice to have: FastAPI, Docker, PostgreSQL.
"""

# Generate embeddings
resume_embedding = generator.generate_embedding(resume_text)
job_embedding = generator.generate_embedding(job_text)

# Calculate match score
match_score = calculator.calculate_match_score(resume_embedding, job_embedding)
qualification = calculator.get_qualification_level(match_score)

print(f"Match Score: {match_score:.2f}/100")
print(f"Qualification Level: {qualification}")

# For multiple candidates
candidates = [
    "Python developer with Django and ML experience",
    "JavaScript developer with React expertise",
    "Data scientist with Python and NLP skills"
]

# Batch process
candidate_embeddings = generator.generate_embeddings_batch(candidates)
scores = []

for candidate, embedding in zip(candidates, candidate_embeddings):
    score = calculator.calculate_match_score(embedding, job_embedding)
    scores.append((score, candidate))

# Rank candidates
scores.sort(reverse=True)
for rank, (score, candidate) in enumerate(scores, 1):
    print(f"{rank}. {score:.2f}/100 - {candidate}")
```

## Performance Tips

1. **Use batch processing** for multiple texts - it's much faster than individual calls
2. **Enable caching** (default) to avoid regenerating embeddings for the same text
3. **Choose the right model**:
   - `all-MiniLM-L6-v2`: Best balance of speed and quality (recommended)
   - `all-mpnet-base-v2`: Best quality but slower
   - TF-IDF: Fastest but less semantic understanding
4. **Reuse generator instances** - model loading is expensive

## Error Handling

```python
from services import EmbeddingGenerationError, SimilarityCalculationError

try:
    embedding = generator.generate_embedding(text)
    score = calculator.calculate_match_score(emb1, emb2)
except EmbeddingGenerationError as e:
    print(f"Embedding error: {e.message}")
    print(f"Details: {e.details}")
except SimilarityCalculationError as e:
    print(f"Similarity error: {e.message}")
    print(f"Details: {e.details}")
```

## Model Information

```python
# Get information about the loaded model
info = generator.get_model_info()
print(f"Model: {info['model_name']}")
print(f"Embedding dimension: {info['embedding_dimension']}")
print(f"Cache enabled: {info['cache_enabled']}")
```

## Requirements

The following packages are required (already in requirements.txt):
- `sentence-transformers>=2.2.2`
- `scikit-learn>=1.3.2`
- `numpy>=1.26.2`

## Next Steps

These components are used by the MatchingEngine service (Task 6) to:
1. Generate embeddings for resumes and job descriptions
2. Calculate similarity scores
3. Rank candidates
4. Identify skill gaps and matches
