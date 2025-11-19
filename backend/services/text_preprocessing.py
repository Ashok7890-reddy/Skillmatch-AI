"""
Text preprocessing module for NLP pipeline.
Provides tokenization, stopword removal, lemmatization, and text cleaning.
"""

import re
from typing import List
import spacy
from nltk.corpus import stopwords
import nltk


# Download required NLTK data (run once)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


# Load spaCy model (use small model for efficiency)
try:
    nlp = spacy.load('en_core_web_sm')
except OSError:
    # If model not found, provide helpful error message
    raise RuntimeError(
        "spaCy model 'en_core_web_sm' not found. "
        "Please install it using: python -m spacy download en_core_web_sm"
    )


def tokenize(text: str) -> List[str]:
    """
    Tokenize text using spaCy.
    
    Args:
        text: Input text to tokenize
        
    Returns:
        List of tokens as strings
    """
    if not text or not text.strip():
        return []
    
    doc = nlp(text)
    tokens = [token.text for token in doc]
    return tokens


def remove_stopwords(tokens: List[str]) -> List[str]:
    """
    Remove English stopwords from token list.
    
    Args:
        tokens: List of tokens
        
    Returns:
        List of tokens with stopwords removed
    """
    if not tokens:
        return []
    
    stop_words = set(stopwords.words('english'))
    filtered_tokens = [token for token in tokens if token.lower() not in stop_words]
    return filtered_tokens


def lemmatize(tokens: List[str]) -> List[str]:
    """
    Lemmatize tokens using spaCy.
    
    Args:
        tokens: List of tokens to lemmatize
        
    Returns:
        List of lemmatized tokens
    """
    if not tokens:
        return []
    
    # Join tokens back to text for spaCy processing
    text = " ".join(tokens)
    doc = nlp(text)
    
    lemmatized_tokens = [token.lemma_ for token in doc]
    return lemmatized_tokens


def clean_text(text: str) -> str:
    """
    Clean text by removing special characters and normalizing whitespace.
    
    Args:
        text: Input text to clean
        
    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    
    # Remove URLs
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove special characters but keep alphanumeric, spaces, and basic punctuation
    text = re.sub(r'[^a-zA-Z0-9\s\.\,\!\?\-]', ' ', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text


def preprocess_pipeline(text: str, remove_stops: bool = True, apply_lemmatization: bool = True) -> str:
    """
    Complete preprocessing pipeline that chains all preprocessing steps.
    
    Args:
        text: Input text to preprocess
        remove_stops: Whether to remove stopwords (default: True)
        apply_lemmatization: Whether to apply lemmatization (default: True)
        
    Returns:
        Preprocessed text as string
    """
    if not text or not text.strip():
        return ""
    
    # Step 1: Clean text
    cleaned_text = clean_text(text)
    
    if not cleaned_text:
        return ""
    
    # Step 2: Tokenize
    tokens = tokenize(cleaned_text)
    
    if not tokens:
        return ""
    
    # Step 3: Remove stopwords (optional)
    if remove_stops:
        tokens = remove_stopwords(tokens)
    
    if not tokens:
        return ""
    
    # Step 4: Lemmatize (optional)
    if apply_lemmatization:
        tokens = lemmatize(tokens)
    
    # Join tokens back to text
    preprocessed_text = " ".join(tokens)
    
    return preprocessed_text


def preprocess_pipeline_tokens(text: str, remove_stops: bool = True, apply_lemmatization: bool = True) -> List[str]:
    """
    Complete preprocessing pipeline that returns tokens instead of text.
    
    Args:
        text: Input text to preprocess
        remove_stops: Whether to remove stopwords (default: True)
        apply_lemmatization: Whether to apply lemmatization (default: True)
        
    Returns:
        List of preprocessed tokens
    """
    if not text or not text.strip():
        return []
    
    # Step 1: Clean text
    cleaned_text = clean_text(text)
    
    if not cleaned_text:
        return []
    
    # Step 2: Tokenize
    tokens = tokenize(cleaned_text)
    
    if not tokens:
        return []
    
    # Step 3: Remove stopwords (optional)
    if remove_stops:
        tokens = remove_stopwords(tokens)
    
    if not tokens:
        return []
    
    # Step 4: Lemmatize (optional)
    if apply_lemmatization:
        tokens = lemmatize(tokens)
    
    return tokens
