"""
PyTorch dataset for vulnerability detection.
"""

from typing import List, Dict, Any
import torch
from torch.utils.data import Dataset

from app.core.logging import logger
from app.dataset.models import CodeSample
from app.ml.tokenization import CodeTokenizer


class VulnerabilityDataset(Dataset):
    """PyTorch dataset for vulnerability detection."""
    
    def __init__(
        self,
        samples: List[CodeSample],
        tokenizer: CodeTokenizer,
        max_length: int = 512
    ):
        """
        Initialize vulnerability dataset.
        
        Args:
            samples: List of code samples
            tokenizer: Code tokenizer
            max_length: Maximum sequence length
        """
        self.samples = samples
        self.tokenizer = tokenizer
        self.max_length = max_length
        
        logger.info(f"Created dataset with {len(samples)} samples")
    
    def __len__(self) -> int:
        """Get dataset size."""
        return len(self.samples)
    
    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        """
        Get item by index.
        
        Args:
            idx: Sample index
            
        Returns:
            Dict containing input_ids, attention_mask, and labels
        """
        sample = self.samples[idx]
        
        # Tokenize code
        encoded = self.tokenizer.tokenize(
            sample.code,
            max_length=self.max_length,
            return_tensors="pt"
        )
        
        # Convert label
        label = 1 if sample.is_vulnerable else 0
        
        return {
            "input_ids": encoded["input_ids"].squeeze(0),
            "attention_mask": encoded["attention_mask"].squeeze(0),
            "labels": torch.tensor(label, dtype=torch.long)
        }
    
    def get_sample_info(self, idx: int) -> CodeSample:
        """
        Get original sample information.
        
        Args:
            idx: Sample index
            
        Returns:
            CodeSample: Original code sample
        """
        return self.samples[idx]


def create_dataloaders(
    train_samples: List[CodeSample],
    val_samples: List[CodeSample],
    tokenizer: CodeTokenizer,
    batch_size: int = 16,
    eval_batch_size: int = 32,
    max_length: int = 512,
    num_workers: int = 0
) -> tuple[torch.utils.data.DataLoader, torch.utils.data.DataLoader]:
    """
    Create training and validation dataloaders.
    
    Args:
        train_samples: Training samples
        val_samples: Validation samples
        tokenizer: Code tokenizer
        batch_size: Training batch size
        eval_batch_size: Evaluation batch size
        max_length: Maximum sequence length
        num_workers: Number of data loading workers
        
    Returns:
        Tuple of (train_loader, val_loader)
    """
    train_dataset = VulnerabilityDataset(train_samples, tokenizer, max_length)
    val_dataset = VulnerabilityDataset(val_samples, tokenizer, max_length)
    
    train_loader = torch.utils.data.DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True
    )
    
    val_loader = torch.utils.data.DataLoader(
        val_dataset,
        batch_size=eval_batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    logger.info(f"Created dataloaders: train={len(train_loader)} batches, val={len(val_loader)} batches")
    
    return train_loader, val_loader
