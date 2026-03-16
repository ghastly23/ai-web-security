"""
Data cleaning and preprocessing module.
"""

import re
from typing import Optional

from app.core.logging import logger


class DataCleaner:
    """Cleaner for code samples."""
    
    def __init__(self):
        """Initialize data cleaner."""
        logger.info("DataCleaner initialized")
    
    def clean_code(self, code: str, language: str) -> str:
        """
        Clean and normalize code.
        
        Args:
            code: Raw source code
            language: Programming language
            
        Returns:
            str: Cleaned code
        """
        code = self._normalize_whitespace(code)
        code = self._remove_comments(code, language)
        code = self._normalize_strings(code)
        
        return code.strip()
    
    def _normalize_whitespace(self, code: str) -> str:
        """Normalize whitespace in code."""
        code = code.replace("\r\n", "\n")
        code = code.replace("\r", "\n")
        code = code.replace("\t", "    ")
        
        code = re.sub(r" +", " ", code)
        code = re.sub(r"\n{3,}", "\n\n", code)
        
        return code
    
    def _remove_comments(self, code: str, language: str) -> str:
        """
        Remove comments based on language.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            str: Code without comments
        """
        if language in ["c", "cpp", "java", "javascript", "go"]:
            code = re.sub(r"//.*?$", "", code, flags=re.MULTILINE)
            code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
        
        elif language == "python":
            code = re.sub(r"#.*?$", "", code, flags=re.MULTILINE)
            code = re.sub(r'""".*?"""', "", code, flags=re.DOTALL)
            code = re.sub(r"'''.*?'''", "", code, flags=re.DOTALL)
        
        return code
    
    def _normalize_strings(self, code: str) -> str:
        """Normalize string literals."""
        code = re.sub(r'"[^"\\]*(\\.[^"\\]*)*"', '"STRING"', code)
        code = re.sub(r"'[^'\\]*(\\.[^'\\]*)*'", "'STRING'", code)
        
        return code
    
    def remove_duplicates(self, codes: list[str]) -> list[str]:
        """
        Remove duplicate code samples.
        
        Args:
            codes: List of code strings
            
        Returns:
            List[str]: Deduplicated codes
        """
        seen = set()
        unique = []
        
        for code in codes:
            code_hash = hash(code)
            if code_hash not in seen:
                seen.add(code_hash)
                unique.append(code)
        
        logger.info(f"Removed {len(codes) - len(unique)} duplicates")
        return unique
    
    def truncate_code(self, code: str, max_length: int = 10000) -> str:
        """
        Truncate code to maximum length.
        
        Args:
            code: Source code
            max_length: Maximum length
            
        Returns:
            str: Truncated code
        """
        if len(code) <= max_length:
            return code
        
        logger.warning(f"Truncating code from {len(code)} to {max_length} chars")
        return code[:max_length]
