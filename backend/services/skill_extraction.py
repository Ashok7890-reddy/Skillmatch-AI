"""
Skill extraction service using NLP and Named Entity Recognition.
Extracts skills from text documents and categorizes them.
"""
import spacy
from typing import List, Dict, Set, Tuple
import re


class SkillExtractionError(Exception):
    """Exception raised for errors during skill extraction"""
    pass


# Skill taxonomy and synonym mappings
SKILL_SYNONYMS = {
    # Programming Languages
    'js': 'javascript',
    'ts': 'typescript',
    'py': 'python',
    'golang': 'go',
    'c++': 'cpp',
    'c#': 'csharp',
    '.net': 'dotnet',
    
    # Frameworks and Libraries
    'react.js': 'react',
    'reactjs': 'react',
    'vue.js': 'vue',
    'vuejs': 'vue',
    'angular.js': 'angular',
    'angularjs': 'angular',
    'node.js': 'nodejs',
    'express.js': 'express',
    'next.js': 'nextjs',
    
    # Databases
    'postgres': 'postgresql',
    'mongo': 'mongodb',
    'mssql': 'sql server',
    
    # Cloud and DevOps
    'aws': 'amazon web services',
    'gcp': 'google cloud platform',
    'k8s': 'kubernetes',
    'ci/cd': 'continuous integration',
    
    # Machine Learning
    'ml': 'machine learning',
    'ai': 'artificial intelligence',
    'dl': 'deep learning',
    'nlp': 'natural language processing',
    'cv': 'computer vision',
    
    # Methodologies
    'oop': 'object oriented programming',
    'tdd': 'test driven development',
    'bdd': 'behavior driven development',
}

# Technical skills dictionary
TECHNICAL_SKILLS = {
    # Programming Languages
    'python', 'javascript', 'java', 'typescript', 'cpp', 'csharp', 'go', 'rust',
    'ruby', 'php', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'shell',
    'bash', 'powershell', 'sql', 'html', 'css', 'sass', 'less',
    
    # Web Frameworks
    'react', 'angular', 'vue', 'django', 'flask', 'fastapi', 'express', 'nodejs',
    'spring', 'spring boot', 'asp.net', 'dotnet', 'rails', 'laravel', 'nextjs',
    'nuxt', 'svelte', 'ember',
    
    # Databases
    'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra',
    'dynamodb', 'oracle', 'sql server', 'sqlite', 'mariadb', 'neo4j', 'couchdb',
    
    # Cloud Platforms
    'aws', 'amazon web services', 'azure', 'google cloud platform', 'gcp',
    'heroku', 'digitalocean', 'ibm cloud',
    
    # DevOps and Tools
    'docker', 'kubernetes', 'jenkins', 'gitlab', 'github', 'terraform',
    'ansible', 'chef', 'puppet', 'vagrant', 'circleci', 'travis ci',
    'continuous integration', 'continuous deployment', 'git', 'svn',
    
    # Machine Learning
    'machine learning', 'deep learning', 'artificial intelligence',
    'natural language processing', 'computer vision', 'tensorflow', 'pytorch',
    'keras', 'scikit-learn', 'pandas', 'numpy', 'opencv', 'nltk', 'spacy',
    
    # Data Science
    'data analysis', 'data visualization', 'tableau', 'power bi', 'jupyter',
    'apache spark', 'hadoop', 'kafka', 'airflow', 'etl',
    
    # Mobile Development
    'android', 'ios', 'react native', 'flutter', 'xamarin', 'ionic',
    
    # Testing
    'junit', 'pytest', 'jest', 'mocha', 'selenium', 'cypress', 'testng',
    'unit testing', 'integration testing', 'test driven development',
    
    # Architecture and Design
    'microservices', 'rest api', 'graphql', 'soap', 'grpc', 'websockets',
    'object oriented programming', 'functional programming', 'design patterns',
    'solid principles', 'clean code', 'agile', 'scrum', 'kanban',
}

# Soft skills dictionary
SOFT_SKILLS = {
    'communication', 'leadership', 'teamwork', 'problem solving', 'critical thinking',
    'time management', 'adaptability', 'creativity', 'collaboration', 'presentation',
    'negotiation', 'conflict resolution', 'emotional intelligence', 'mentoring',
    'project management', 'stakeholder management', 'decision making', 'analytical',
    'attention to detail', 'multitasking', 'self-motivated', 'proactive',
}

# Certifications and qualifications
CERTIFICATIONS = {
    'aws certified', 'azure certified', 'google cloud certified', 'pmp',
    'scrum master', 'csm', 'psm', 'cissp', 'ceh', 'comptia', 'ccna', 'ccnp',
    'cka', 'ckad', 'tensorflow certified', 'oracle certified', 'microsoft certified',
    'red hat certified', 'itil', 'six sigma', 'prince2', 'togaf',
}

# Tools and software
TOOLS = {
    'jira', 'confluence', 'slack', 'trello', 'asana', 'notion', 'figma', 'sketch',
    'adobe xd', 'photoshop', 'illustrator', 'vs code', 'intellij', 'eclipse',
    'visual studio', 'postman', 'insomnia', 'swagger', 'linux', 'unix', 'windows',
    'macos', 'vim', 'emacs', 'sublime text',
}


def load_spacy_model(model_name: str = 'en_core_web_sm'):
    """
    Load spaCy NLP model.
    
    Args:
        model_name: Name of the spaCy model to load
        
    Returns:
        Loaded spaCy model
        
    Raises:
        SkillExtractionError: If model cannot be loaded
    """
    try:
        nlp = spacy.load(model_name)
        return nlp
    except OSError:
        raise SkillExtractionError(
            f"spaCy model '{model_name}' not found. "
            f"Please install it using: python -m spacy download {model_name}"
        )


def extract_named_entities(text: str, nlp) -> List[Tuple[str, str]]:
    """
    Extract named entities from text using spaCy NER.
    
    Args:
        text: Input text to extract entities from
        nlp: Loaded spaCy model
        
    Returns:
        List of tuples (entity_text, entity_label)
    """
    doc = nlp(text)
    entities = [(ent.text, ent.label_) for ent in doc.ents]
    return entities


def extract_skill_phrases(text: str) -> Set[str]:
    """
    Extract potential skill phrases from text using pattern matching.
    Looks for known skills and multi-word technical terms.
    
    Args:
        text: Input text to extract skills from
        
    Returns:
        Set of extracted skill phrases
    """
    text_lower = text.lower()
    found_skills = set()
    
    # Combine all skill dictionaries
    all_skills = (TECHNICAL_SKILLS | SOFT_SKILLS | CERTIFICATIONS | TOOLS)
    
    # Look for exact matches of known skills
    for skill in all_skills:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
    
    # Extract noun chunks that might be skills
    # This is a simple approach - could be enhanced with more sophisticated NLP
    words = text_lower.split()
    for i in range(len(words)):
        # Check single words
        word = words[i].strip('.,;:!?()')
        if word in all_skills:
            found_skills.add(word)
        
        # Check two-word phrases
        if i < len(words) - 1:
            two_word = f"{words[i]} {words[i+1]}".strip('.,;:!?()')
            if two_word in all_skills:
                found_skills.add(two_word)
        
        # Check three-word phrases
        if i < len(words) - 2:
            three_word = f"{words[i]} {words[i+1]} {words[i+2]}".strip('.,;:!?()')
            if three_word in all_skills:
                found_skills.add(three_word)
    
    return found_skills


def normalize_skill_name(skill: str) -> str:
    """
    Normalize skill name by handling synonyms and standardizing format.
    
    Args:
        skill: Skill name to normalize
        
    Returns:
        Normalized skill name
    """
    skill_lower = skill.lower().strip()
    
    # Check if it's a known synonym
    if skill_lower in SKILL_SYNONYMS:
        return SKILL_SYNONYMS[skill_lower]
    
    # Return lowercase normalized version
    return skill_lower


def categorize_skill(skill: str) -> str:
    """
    Categorize a skill into one of the predefined categories.
    
    Args:
        skill: Skill name to categorize
        
    Returns:
        Category name: 'technical', 'soft_skill', 'certification', 'tool', or 'other'
    """
    skill_normalized = normalize_skill_name(skill)
    
    if skill_normalized in TECHNICAL_SKILLS:
        return 'technical'
    elif skill_normalized in SOFT_SKILLS:
        return 'soft_skill'
    elif skill_normalized in CERTIFICATIONS:
        return 'certification'
    elif skill_normalized in TOOLS:
        return 'tool'
    else:
        # Try to infer category from context
        if any(cert_word in skill_normalized for cert_word in ['certified', 'certification', 'certificate']):
            return 'certification'
        return 'technical'  # Default to technical for unknown skills


def build_skill_dictionary() -> Dict[str, Set[str]]:
    """
    Build a comprehensive skill dictionary organized by category.
    
    Returns:
        Dictionary mapping categories to sets of skills
    """
    return {
        'technical': TECHNICAL_SKILLS,
        'soft_skill': SOFT_SKILLS,
        'certification': CERTIFICATIONS,
        'tool': TOOLS,
    }


def extract_skills_from_text(text: str, nlp=None, use_ner: bool = True) -> List[Dict[str, any]]:
    """
    Extract skills from text using multiple approaches.
    
    Args:
        text: Input text to extract skills from
        nlp: Optional loaded spaCy model (will load if not provided)
        use_ner: Whether to use NER in addition to pattern matching
        
    Returns:
        List of dictionaries containing skill information
    """
    if not text or not text.strip():
        return []
    
    # Extract skills using pattern matching
    found_skills = extract_skill_phrases(text)
    
    # Optionally use NER to find additional entities
    if use_ner and nlp:
        entities = extract_named_entities(text, nlp)
        # Add entities that might be skills (ORG, PRODUCT, etc.)
        for entity_text, entity_label in entities:
            if entity_label in ['ORG', 'PRODUCT', 'GPE', 'NORP']:
                entity_lower = entity_text.lower()
                # Check if it matches known skills
                if entity_lower in (TECHNICAL_SKILLS | TOOLS | CERTIFICATIONS):
                    found_skills.add(entity_lower)
    
    # Build result list with skill details
    skills = []
    for skill in found_skills:
        normalized = normalize_skill_name(skill)
        category = categorize_skill(skill)
        
        skills.append({
            'name': skill,
            'normalized_name': normalized,
            'category': category,
            'confidence': 1.0  # Default confidence, can be enhanced
        })
    
    return skills
