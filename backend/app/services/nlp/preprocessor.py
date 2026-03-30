"""
Text preprocessing for Vietnamese NLP
"""
import re
from typing import List, Tuple
from underthesea import word_tokenize


class VietnamesePreprocessor:
    """Vietnamese text preprocessor"""
    
    def __init__(self):
        """Initialize preprocessor"""
        self.url_pattern = re.compile(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_pattern = re.compile(r'(\+84|0)[0-9]{9,10}')
        self.special_chars = re.compile(r'[^\w\s\.,!?;:\-\(\)]', re.UNICODE)
        
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize Vietnamese text
        
        Args:
            text: Raw text input
            
        Returns:
            Cleaned text
        """
        # Remove URLs
        text = self.url_pattern.sub(' [URL] ', text)
        
        # Remove emails
        text = self.email_pattern.sub(' [EMAIL] ', text)
        
        # Remove phone numbers
        text = self.phone_pattern.sub(' [PHONE] ', text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters (keep Vietnamese characters)
        # text = self.special_chars.sub(' ', text)
        
        # Normalize Vietnamese characters
        text = self.normalize_vietnamese(text)
        
        return text.strip()
    
    def normalize_vietnamese(self, text: str) -> str:
        """
        Normalize Vietnamese text
        
        Args:
            text: Input text
            
        Returns:
            Normalized text
        """
        # Convert to lowercase for consistency (optional)
        # text = text.lower()
        
        # Remove extra spaces
        text = ' '.join(text.split())
        
        return text
    
    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize Vietnamese text using underthesea
        
        Args:
            text: Input text
            
        Returns:
            List of tokens
        """
        try:
            tokens = word_tokenize(text, format="text")
            return tokens.split()
        except Exception as e:
            # Fallback to simple split
            return text.split()
    
    def segment_sentences(self, text: str) -> List[str]:
        """
        Segment text into sentences
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Simple sentence segmentation for Vietnamese
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def preprocess(self, text: str, tokenize: bool = True) -> Tuple[str, List[str]]:
        """
        Full preprocessing pipeline
        
        Args:
            text: Raw input text
            tokenize: Whether to tokenize
            
        Returns:
            Tuple of (cleaned_text, tokens)
        """
        # Clean text
        cleaned = self.clean_text(text)
        
        # Tokenize if requested
        tokens = self.tokenize(cleaned) if tokenize else []
        
        return cleaned, tokens
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """
        Extract keywords from text (simple frequency-based)
        
        Args:
            text: Input text
            top_n: Number of top keywords
            
        Returns:
            List of keywords
        """
        tokens = self.tokenize(text.lower())
        
        # Remove stopwords (basic Vietnamese stopwords)
        stopwords = {
            'và', 'của', 'có', 'được', 'trong', 'là', 'với', 'cho', 
            'từ', 'này', 'đó', 'các', 'một', 'những', 'để', 'không',
            'đã', 'sẽ', 'bị', 'hay', 'hoặc', 'nhưng', 'mà', 'nếu'
        }
        
        tokens = [t for t in tokens if t not in stopwords and len(t) > 1]
        
        # Count frequency
        from collections import Counter
        freq = Counter(tokens)
        
        return [word for word, _ in freq.most_common(top_n)]


# Singleton instance
preprocessor = VietnamesePreprocessor()
