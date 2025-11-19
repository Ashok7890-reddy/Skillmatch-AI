"""
SkillExtractor class for extracting and managing skills from text documents.
Provides high-level interface for skill extraction with confidence scoring.
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
from collections import Counter, defaultdict

from .skill_extraction import (
    load_spacy_model,
    extract_skills_from_text,
    normalize_skill_name,
    categorize_skill,
    SkillExtractionError
)


@dataclass
class ExtractedSkill:
    """Data class representing an extracted skill with metadata"""
    name: str
    normalized_name: str
    category: str
    confidence: float = 1.0
    frequency: int = 1
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'name': self.name,
            'normalized_name': self.normalized_name,
            'category': self.category,
            'confidence': self.confidence,
            'frequency': self.frequency
        }


class SkillExtractor:
    """
    High-level skill extraction service that extracts, categorizes,
    and normalizes skills from text documents.
    
    This class provides methods to:
    - Extract skills from text and return Skill objects
    - Categorize skills by type (technical, soft_skill, certification, tool)
    - Normalize skill names to handle synonyms
    - Calculate confidence scores for extracted skills
    """
    
    def __init__(self, model_name: str = 'en_core_web_sm', use_ner: bool = True):
        """
        Initialize the SkillExtractor.
        
        Args:
            model_name: Name of the spaCy model to use for NER
            use_ner: Whether to use Named Entity Recognition
            
        Raises:
            SkillExtractionError: If spaCy model cannot be loaded
        """
        self.model_name = model_name
        self.use_ner = use_ner
        self.nlp = None
        
        # Load spaCy model if NER is enabled
        if self.use_ner:
            try:
                self.nlp = load_spacy_model(model_name)
            except SkillExtractionError as e:
                # Fall back to pattern matching only
                print(f"Warning: {e}. Falling back to pattern matching only.")
                self.use_ner = False
    
    def extract_skills(self, text: str) -> List[ExtractedSkill]:
        """
        Extract skills from text and return list of ExtractedSkill objects.
        
        This method:
        1. Extracts skills using pattern matching and optionally NER
        2. Normalizes skill names
        3. Categorizes skills
        4. Calculates confidence scores based on frequency and context
        
        Args:
            text: Input text to extract skills from
            
        Returns:
            List of ExtractedSkill objects with metadata
            
        Raises:
            SkillExtractionError: If text processing fails
        """
        if not text or not text.strip():
            return []
        
        try:
            # Extract raw skills using the extraction service
            raw_skills = extract_skills_from_text(text, self.nlp, self.use_ner)
            
            # Count skill frequencies for confidence scoring
            skill_counter = Counter()
            skill_data = {}
            
            for skill_info in raw_skills:
                normalized = skill_info['normalized_name']
                skill_counter[normalized] += 1
                
                # Store the first occurrence data
                if normalized not in skill_data:
                    skill_data[normalized] = {
                        'name': skill_info['name'],
                        'category': skill_info['category']
                    }
            
            # Calculate confidence scores and create ExtractedSkill objects
            extracted_skills = []
            max_frequency = max(skill_counter.values()) if skill_counter else 1
            
            for normalized_name, frequency in skill_counter.items():
                skill_info = skill_data[normalized_name]
                
                # Calculate confidence based on frequency
                # Skills mentioned multiple times get higher confidence
                confidence = self._calculate_confidence(frequency, max_frequency, text)
                
                extracted_skill = ExtractedSkill(
                    name=skill_info['name'],
                    normalized_name=normalized_name,
                    category=skill_info['category'],
                    confidence=confidence,
                    frequency=frequency
                )
                extracted_skills.append(extracted_skill)
            
            # Sort by confidence (descending) and then by name
            extracted_skills.sort(key=lambda s: (-s.confidence, s.name))
            
            return extracted_skills
            
        except Exception as e:
            raise SkillExtractionError(f"Failed to extract skills: {str(e)}")
    
    def categorize_skills(self, skills: List[ExtractedSkill]) -> Dict[str, List[ExtractedSkill]]:
        """
        Group skills by category.
        
        Args:
            skills: List of ExtractedSkill objects to categorize
            
        Returns:
            Dictionary mapping category names to lists of skills
            Example: {
                'technical': [skill1, skill2, ...],
                'soft_skill': [skill3, ...],
                'certification': [skill4, ...],
                'tool': [skill5, ...]
            }
        """
        categorized = defaultdict(list)
        
        for skill in skills:
            categorized[skill.category].append(skill)
        
        # Sort skills within each category by confidence
        for category in categorized:
            categorized[category].sort(key=lambda s: (-s.confidence, s.name))
        
        return dict(categorized)
    
    def normalize_skill_names(self, skills: List[ExtractedSkill]) -> List[ExtractedSkill]:
        """
        Normalize skill names to handle synonyms and variations.
        
        This method ensures that different variations of the same skill
        (e.g., "JS" and "JavaScript", "ML" and "Machine Learning")
        are represented consistently.
        
        Args:
            skills: List of ExtractedSkill objects to normalize
            
        Returns:
            List of ExtractedSkill objects with normalized names,
            with duplicates merged and frequencies combined
        """
        # Group skills by normalized name
        normalized_groups = defaultdict(list)
        
        for skill in skills:
            # Re-normalize to ensure consistency
            normalized = normalize_skill_name(skill.name)
            normalized_groups[normalized].append(skill)
        
        # Merge duplicate skills
        merged_skills = []
        
        for normalized_name, skill_group in normalized_groups.items():
            if len(skill_group) == 1:
                # Single skill, just update normalized name
                skill = skill_group[0]
                skill.normalized_name = normalized_name
                merged_skills.append(skill)
            else:
                # Multiple skills with same normalized name - merge them
                # Use the most common original name
                name_counter = Counter(s.name for s in skill_group)
                most_common_name = name_counter.most_common(1)[0][0]
                
                # Sum frequencies and average confidence
                total_frequency = sum(s.frequency for s in skill_group)
                avg_confidence = sum(s.confidence for s in skill_group) / len(skill_group)
                
                # Use category from highest confidence skill
                best_skill = max(skill_group, key=lambda s: s.confidence)
                
                merged_skill = ExtractedSkill(
                    name=most_common_name,
                    normalized_name=normalized_name,
                    category=best_skill.category,
                    confidence=avg_confidence,
                    frequency=total_frequency
                )
                merged_skills.append(merged_skill)
        
        # Sort by confidence
        merged_skills.sort(key=lambda s: (-s.confidence, s.name))
        
        return merged_skills
    
    def _calculate_confidence(self, frequency: int, max_frequency: int, text: str) -> float:
        """
        Calculate confidence score for a skill based on frequency and context.
        
        Confidence scoring factors:
        - Frequency: Skills mentioned multiple times get higher scores
        - Relative frequency: Normalized against the most frequent skill
        - Base confidence: Minimum confidence of 0.6 for any detected skill
        
        Args:
            frequency: Number of times the skill appears
            max_frequency: Maximum frequency of any skill in the text
            text: Original text (for potential context analysis)
            
        Returns:
            Confidence score between 0.6 and 1.0
        """
        # Base confidence for any detected skill
        base_confidence = 0.6
        
        # Frequency-based boost (up to 0.4 additional points)
        if max_frequency > 0:
            frequency_boost = (frequency / max_frequency) * 0.4
        else:
            frequency_boost = 0.0
        
        confidence = base_confidence + frequency_boost
        
        # Ensure confidence is between 0.6 and 1.0
        confidence = max(0.6, min(1.0, confidence))
        
        return round(confidence, 2)
    
    def extract_and_categorize(self, text: str) -> Dict[str, List[ExtractedSkill]]:
        """
        Convenience method to extract and categorize skills in one call.
        
        Args:
            text: Input text to extract skills from
            
        Returns:
            Dictionary mapping category names to lists of skills
        """
        skills = self.extract_skills(text)
        return self.categorize_skills(skills)
    
    def get_skill_summary(self, text: str) -> Dict[str, any]:
        """
        Get a comprehensive summary of skills extracted from text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary containing:
            - total_skills: Total number of unique skills
            - skills_by_category: Skills grouped by category
            - top_skills: Top 10 skills by confidence
            - category_counts: Count of skills in each category
        """
        skills = self.extract_skills(text)
        categorized = self.categorize_skills(skills)
        
        return {
            'total_skills': len(skills),
            'skills_by_category': {
                category: [s.to_dict() for s in skill_list]
                for category, skill_list in categorized.items()
            },
            'top_skills': [s.to_dict() for s in skills[:10]],
            'category_counts': {
                category: len(skill_list)
                for category, skill_list in categorized.items()
            }
        } 