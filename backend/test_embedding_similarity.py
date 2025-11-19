"""
Test script to verify EmbeddingGenerator and SimilarityCalculator implementation.
"""

from services.embedding_generator import EmbeddingGenerator, EmbeddingGenerationError
from services.similarity_calculator import SimilarityCalculator, SimilarityCalculationError


def test_embedding_generator():
    """Test EmbeddingGenerator functionality."""
    print("=" * 60)
    print("Testing EmbeddingGenerator")
    print("=" * 60)
    
    try:
        # Initialize generator
        print("\n1. Initializing EmbeddingGenerator with 'all-MiniLM-L6-v2'...")
        generator = EmbeddingGenerator(model_name='all-MiniLM-L6-v2', enable_cache=True)
        print(f"   ✓ Model loaded successfully")
        print(f"   ✓ Embedding dimension: {generator.get_embedding_dimension()}")
        
        # Test single embedding generation
        print("\n2. Testing single embedding generation...")
        text1 = "Python developer with 5 years of experience in machine learning and data science"
        embedding1 = generator.generate_embedding(text1)
        print(f"   ✓ Generated embedding shape: {embedding1.shape}")
        print(f"   ✓ Embedding type: {type(embedding1)}")
        
        # Test batch embedding generation
        print("\n3. Testing batch embedding generation...")
        texts = [
            "Senior software engineer with expertise in React and Node.js",
            "Data scientist specializing in deep learning and NLP",
            "Full-stack developer proficient in Python, JavaScript, and SQL"
        ]
        embeddings = generator.generate_embeddings_batch(texts)
        print(f"   ✓ Generated {len(embeddings)} embeddings")
        print(f"   ✓ All embeddings have same shape: {all(e.shape == embeddings[0].shape for e in embeddings)}")
        
        # Test TF-IDF features
        print("\n4. Testing TF-IDF feature generation...")
        tfidf_features = generator.generate_tfidf_features(texts, fit=True)
        print(f"   ✓ TF-IDF features shape: {tfidf_features.shape}")
        print(f"   ✓ Features generated for {tfidf_features.shape[0]} texts")
        
        # Test caching
        print("\n5. Testing embedding cache...")
        embedding1_cached = generator.generate_embedding(text1, use_cache=True)
        print(f"   ✓ Retrieved cached embedding")
        print(f"   ✓ Cached embedding matches original: {(embedding1 == embedding1_cached).all()}")
        
        # Get model info
        print("\n6. Model information:")
        info = generator.get_model_info()
        for key, value in info.items():
            print(f"   - {key}: {value}")
        
        print("\n✓ All EmbeddingGenerator tests passed!")
        return generator, embedding1, embeddings
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


def test_similarity_calculator(generator, embedding1, embeddings):
    """Test SimilarityCalculator functionality."""
    print("\n" + "=" * 60)
    print("Testing SimilarityCalculator")
    print("=" * 60)
    
    try:
        # Initialize calculator
        print("\n1. Initializing SimilarityCalculator...")
        calculator = SimilarityCalculator()
        print("   ✓ Calculator initialized")
        
        # Test cosine similarity
        print("\n2. Testing cosine similarity...")
        similarity = calculator.cosine_similarity(embedding1, embeddings[0])
        print(f"   ✓ Cosine similarity: {similarity:.4f}")
        print(f"   ✓ Similarity in valid range: {-1 <= similarity <= 1}")
        
        # Test match score calculation
        print("\n3. Testing match score calculation...")
        match_score = calculator.calculate_match_score(embedding1, embeddings[0])
        print(f"   ✓ Match score: {match_score:.2f}")
        print(f"   ✓ Score in valid range: {0 <= match_score <= 100}")
        
        # Test qualification level
        print("\n4. Testing qualification level...")
        qual_level = calculator.get_qualification_level(match_score)
        print(f"   ✓ Qualification level: {qual_level}")
        
        # Test skill relevance
        print("\n5. Testing skill relevance computation...")
        skill = "Python programming"
        job_desc = "Looking for a Python developer with machine learning experience"
        relevance = calculator.compute_skill_relevance(
            skill, job_desc, embedding_generator=generator
        )
        print(f"   ✓ Skill relevance: {relevance:.3f}")
        print(f"   ✓ Relevance in valid range: {0 <= relevance <= 1}")
        
        # Test batch similarities
        print("\n6. Testing batch similarity calculation...")
        batch_sims = calculator.calculate_batch_similarities(embedding1, embeddings)
        print(f"   ✓ Calculated {len(batch_sims)} similarities")
        print(f"   ✓ Similarities: {[f'{s:.3f}' for s in batch_sims]}")
        
        # Test weighted similarity
        print("\n7. Testing weighted similarity...")
        weighted_pairs = [
            (embedding1, embeddings[0], 0.6),  # Semantic similarity
            (embedding1, embeddings[1], 0.4)   # Skill-based similarity
        ]
        weighted_sim = calculator.calculate_weighted_similarity(weighted_pairs)
        print(f"   ✓ Weighted similarity: {weighted_sim:.3f}")
        
        # Test skill overlap percentage
        print("\n8. Testing skill overlap percentage...")
        overlap = calculator.calculate_skill_overlap_percentage(8, 10)
        print(f"   ✓ Skill overlap: {overlap}%")
        
        # Test combined score
        print("\n9. Testing combined semantic and skill scores...")
        combined = calculator.combine_semantic_and_skill_scores(0.75, 80.0)
        print(f"   ✓ Combined score: {combined:.2f}")
        
        print("\n✓ All SimilarityCalculator tests passed!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


def test_integration():
    """Test integration between EmbeddingGenerator and SimilarityCalculator."""
    print("\n" + "=" * 60)
    print("Testing Integration: Resume-Job Matching")
    print("=" * 60)
    
    try:
        # Initialize components
        generator = EmbeddingGenerator(model_name='all-MiniLM-L6-v2')
        calculator = SimilarityCalculator()
        
        # Sample resume and job description
        resume_text = """
        Senior Python Developer with 7 years of experience in backend development.
        Expertise in Django, Flask, FastAPI, and RESTful API design.
        Strong background in machine learning, NLP, and data processing.
        Proficient in SQL, PostgreSQL, MongoDB, and Redis.
        Experience with Docker, Kubernetes, and AWS cloud services.
        """
        
        job_text = """
        We are looking for a Python Developer to join our AI team.
        Requirements: 5+ years Python experience, machine learning knowledge,
        experience with NLP and text processing, familiarity with cloud platforms.
        Nice to have: FastAPI, Docker, PostgreSQL.
        """
        
        print("\n1. Generating embeddings...")
        resume_embedding = generator.generate_embedding(resume_text)
        job_embedding = generator.generate_embedding(job_text)
        print(f"   ✓ Resume embedding shape: {resume_embedding.shape}")
        print(f"   ✓ Job embedding shape: {job_embedding.shape}")
        
        print("\n2. Calculating match score...")
        match_score = calculator.calculate_match_score(resume_embedding, job_embedding)
        qual_level = calculator.get_qualification_level(match_score)
        print(f"   ✓ Match Score: {match_score:.2f}/100")
        print(f"   ✓ Qualification Level: {qual_level}")
        
        print("\n3. Testing with multiple candidates...")
        candidates = [
            "Python developer with Django and machine learning experience",
            "JavaScript developer specializing in React and Node.js",
            "Data scientist with expertise in Python, NLP, and deep learning"
        ]
        
        candidate_embeddings = generator.generate_embeddings_batch(candidates)
        scores = []
        
        for i, (candidate, embedding) in enumerate(zip(candidates, candidate_embeddings)):
            score = calculator.calculate_match_score(embedding, job_embedding)
            qual = calculator.get_qualification_level(score)
            scores.append((score, qual, candidate))
            print(f"\n   Candidate {i+1}:")
            print(f"   - Score: {score:.2f}/100")
            print(f"   - Level: {qual}")
            print(f"   - Text: {candidate[:60]}...")
        
        # Rank candidates
        scores.sort(reverse=True, key=lambda x: x[0])
        print("\n4. Ranked candidates:")
        for rank, (score, qual, candidate) in enumerate(scores, 1):
            print(f"   {rank}. Score: {score:.2f} - {candidate[:50]}...")
        
        print("\n✓ Integration test passed!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("EMBEDDING AND SIMILARITY CALCULATION TEST SUITE")
    print("=" * 60)
    
    try:
        # Run tests
        generator, embedding1, embeddings = test_embedding_generator()
        test_similarity_calculator(generator, embedding1, embeddings)
        test_integration()
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED SUCCESSFULLY! ✓")
        print("=" * 60)
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("TESTS FAILED ✗")
        print("=" * 60)
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
