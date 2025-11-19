# SkillExtractor Usage Guide

## Overview
The `SkillExtractor` class provides a high-level interface for extracting, categorizing, and normalizing skills from text documents.

## Quick Start

```python
from services.skill_extractor import SkillExtractor

# Initialize the extractor
extractor = SkillExtractor(use_ner=False)  # or use_ner=True for NER support

# Extract skills from text
text = "Python developer with React and AWS experience"
skills = extractor.extract_skills(text)

# Each skill has: name, normalized_name, category, confidence, frequency
for skill in skills:
    print(f"{skill.name} ({skill.category}): {skill.confidence}")
```

## Core Methods

### 1. extract_skills(text: str) -> List[ExtractedSkill]
Extracts skills from text and returns a list of `ExtractedSkill` objects.

**Returns:**
- List of `ExtractedSkill` objects with:
  - `name`: Original skill name
  - `normalized_name`: Normalized version (handles synonyms)
  - `category`: Skill category (technical, soft_skill, certification, tool)
  - `confidence`: Confidence score (0.6 to 1.0)
  - `frequency`: Number of times skill appears in text

**Example:**
```python
skills = extractor.extract_skills("Python, JavaScript, and leadership skills")
# Returns: [ExtractedSkill(name='python', ...), ExtractedSkill(name='javascript', ...), ...]
```

### 2. categorize_skills(skills: List[ExtractedSkill]) -> Dict[str, List[ExtractedSkill]]
Groups skills by category.

**Returns:**
- Dictionary mapping category names to lists of skills

**Example:**
```python
categorized = extractor.categorize_skills(skills)
# Returns: {
#   'technical': [skill1, skill2, ...],
#   'soft_skill': [skill3, ...],
#   'certification': [skill4, ...],
#   'tool': [skill5, ...]
# }
```

### 3. normalize_skill_names(skills: List[ExtractedSkill]) -> List[ExtractedSkill]
Normalizes skill names to handle synonyms and variations.

**Features:**
- Merges synonyms (e.g., "JS" and "JavaScript")
- Combines frequencies for duplicate skills
- Averages confidence scores

**Example:**
```python
# Input: [ExtractedSkill(name='JS', ...), ExtractedSkill(name='JavaScript', ...)]
normalized = extractor.normalize_skill_names(skills)
# Output: [ExtractedSkill(name='JavaScript', frequency=2, ...)]
```

## Convenience Methods

### extract_and_categorize(text: str) -> Dict[str, List[ExtractedSkill]]
Extracts and categorizes skills in one call.

```python
categorized = extractor.extract_and_categorize(resume_text)
```

### get_skill_summary(text: str) -> Dict
Returns a comprehensive summary of extracted skills.

```python
summary = extractor.get_skill_summary(text)
# Returns: {
#   'total_skills': 15,
#   'skills_by_category': {...},
#   'top_skills': [...],
#   'category_counts': {'technical': 10, 'soft_skill': 5}
# }
```

## Confidence Scoring

Confidence scores are calculated based on:
- **Frequency**: Skills mentioned multiple times get higher scores
- **Relative frequency**: Normalized against the most frequent skill
- **Base confidence**: Minimum of 0.6 for any detected skill

Formula: `confidence = 0.6 + (frequency / max_frequency) * 0.4`

## Integration with Database

Convert `ExtractedSkill` to dictionary for database storage:

```python
skill = skills[0]
skill_dict = skill.to_dict()
# Use skill_dict to create database Skill model
```

## Skill Categories

- **technical**: Programming languages, frameworks, databases, cloud platforms
- **soft_skill**: Communication, leadership, teamwork, problem-solving
- **certification**: AWS certified, PMP, Scrum Master, etc.
- **tool**: JIRA, Git, Docker, VS Code, etc.

## Synonym Handling

The extractor automatically handles common synonyms:
- JS → JavaScript
- ML → Machine Learning
- AWS → Amazon Web Services
- K8s → Kubernetes
- And many more...

## Error Handling

```python
from services.skill_extraction import SkillExtractionError

try:
    skills = extractor.extract_skills(text)
except SkillExtractionError as e:
    print(f"Error extracting skills: {e}")
```

## Performance Tips

1. **Disable NER for faster processing**: Set `use_ner=False` if you don't need Named Entity Recognition
2. **Batch processing**: Extract skills from multiple documents in a loop
3. **Caching**: Consider caching results for frequently analyzed documents

## Example: Resume-Job Matching

```python
# Extract skills from resume
resume_skills = extractor.extract_skills(resume_text)

# Extract skills from job description
job_skills = extractor.extract_skills(job_description)

# Find matched skills
resume_skill_names = {s.normalized_name for s in resume_skills}
job_skill_names = {s.normalized_name for s in job_skills}

matched = resume_skill_names & job_skill_names
missing = job_skill_names - resume_skill_names

print(f"Matched skills: {matched}")
print(f"Missing skills: {missing}")
```
