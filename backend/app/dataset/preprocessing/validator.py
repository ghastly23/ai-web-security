"""
Data validation and sanitization module.
"""

import re
from typing import Optional, List

from app.core.logging import logger
from app.dataset.models import CodeSample


class DataValidator:
    """Validator for code samples and dataset integrity."""
    
    MIN_CODE_LENGTH = 10
    MAX_CODE_LENGTH = 50000
    
    SUSPICIOUS_PATTERNS = [
        r"<script[^>]*>.*?</script>",
        r"eval\s*\(",
        r"exec\s*\(",
        r"__import__\s*\(",
    ]
    
    def __init__(self):
        """Initialize data validator."""
        self.suspicious_regex = [re.compile(p, re.IGNORECASE) for p in self.SUSPICIOUS_PATTERNS]
        logger.info("DataValidator initialized")
    
    def validate_sample(self, sample: CodeSample) -> tuple[bool, Optional[str]]:
        """
        Validate a code sample.
        
        Args:
            sample: Code sample to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not sample.code or not sample.code.strip():
            return False, "Code is empty"
        
        if len(sample.code) < self.MIN_CODE_LENGTH:
            return False, f"Code too short (min {self.MIN_CODE_LENGTH} chars)"
        
        if len(sample.code) > self.MAX_CODE_LENGTH:
            return False, f"Code too long (max {self.MAX_CODE_LENGTH} chars)"
        
        if not self._is_valid_code_structure(sample.code):
            return False, "Invalid code structure"
        
        return True, None
    
    def _is_valid_code_structure(self, code: str) -> bool:
        """
        Check if code has valid structure.
        
        Args:
            code: Source code
            
        Returns:
            bool: True if valid structure
        """
        if not any(c.isalnum() for c in code):
            return False
        
        printable_ratio = sum(c.isprintable() or c in "\n\t\r" for c in code) / len(code)
        if printable_ratio < 0.95:
            return False
        
        return True
    
    def sanitize_code(self, code: str) -> str:
        """
        Sanitize code by removing problematic characters.
        
        Args:
            code: Raw code
            
        Returns:
            str: Sanitized code
        """
        code = code.replace("\r\n", "\n")
        code = code.replace("\r", "\n")
        
        code = re.sub(r"\x00", "", code)
        
        code = re.sub(r"\n{4,}", "\n\n\n", code)
        
        return code.strip()
    
    def check_suspicious_content(self, code: str) -> List[str]:
        """
        Check for suspicious patterns in code.
        
        Args:
            code: Source code
            
        Returns:
            List[str]: List of detected suspicious patterns
        """
        detected = []
        for pattern in self.suspicious_regex:
            if pattern.search(code):
                detected.append(pattern.pattern)
        return detected
    
    def validate_batch(
        self,
        samples: List[CodeSample]
    ) -> tuple[List[CodeSample], List[tuple[CodeSample, str]]]:
        """
        Validate a batch of samples.
        
        Args:
            samples: List of code samples
            
        Returns:
            Tuple of (valid_samples, invalid_samples_with_errors)
        """
        valid = []
        invalid = []
        
        for sample in samples:
            is_valid, error = self.validate_sample(sample)
            if is_valid:
                valid.append(sample)
            else:
                invalid.append((sample, error))
        
        logger.info(f"Validated batch: {len(valid)} valid, {len(invalid)} invalid")
        return valid, invalid
