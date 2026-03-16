"""
Code tokenization module using HuggingFace tokenizers.
"""

from typing import List, Dict, Any, Optional
import torch
from transformers import AutoTokenizer

from app.core.logging import logger
from app.ml.config import ModelConfig


class CodeTokenizer:
    """Tokenizer for source code using CodeBERT."""
    
    def __init__(self, config: ModelConfig):
        """
        Initialize code tokenizer.
        
        Args:
            config: Model configuration
        """
        self.config = config
        self.tokenizer = None
        self._load_tokenizer()
    
    def _load_tokenizer(self) -> None:
        """Load tokenizer from HuggingFace."""
        logger.info(f"Loading tokenizer: {self.config.model_name}")
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config.model_name,
                cache_dir=self.config.cache_dir
            )
            logger.info("Tokenizer loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load tokenizer: {e}")
            raise
    
    def tokenize(
        self,
        code: str,
        max_length: Optional[int] = None,
        return_tensors: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Tokenize source code.
        
        Args:
            code: Source code string
            max_length: Maximum sequence length
            return_tensors: Return format ('pt' for PyTorch)
            
        Returns:
            Dict containing input_ids, attention_mask, etc.
        """
        if max_length is None:
            max_length = self.config.max_length
        
        encoded = self.tokenizer(
            code,
            max_length=max_length,
            truncation=self.config.truncation,
            padding=self.config.padding,
            return_tensors=return_tensors
        )
        
        return encoded
    
    def tokenize_batch(
        self,
        codes: List[str],
        max_length: Optional[int] = None,
        return_tensors: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Tokenize batch of source codes.
        
        Args:
            codes: List of source code strings
            max_length: Maximum sequence length
            return_tensors: Return format ('pt' for PyTorch)
            
        Returns:
            Dict containing batched input_ids, attention_mask, etc.
        """
        if max_length is None:
            max_length = self.config.max_length
        
        encoded = self.tokenizer(
            codes,
            max_length=max_length,
            truncation=self.config.truncation,
            padding=self.config.padding,
            return_tensors=return_tensors
        )
        
        return encoded
    
    def decode(self, token_ids: List[int]) -> str:
        """
        Decode token IDs back to text.
        
        Args:
            token_ids: List of token IDs
            
        Returns:
            str: Decoded text
        """
        return self.tokenizer.decode(token_ids, skip_special_tokens=True)
    
    def get_vocab_size(self) -> int:
        """Get vocabulary size."""
        return len(self.tokenizer)
    
    def save(self, path: str) -> None:
        """
        Save tokenizer to disk.
        
        Args:
            path: Save path
        """
        self.tokenizer.save_pretrained(path)
        logger.info(f"Tokenizer saved to {path}")
