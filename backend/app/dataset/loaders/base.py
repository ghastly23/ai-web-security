"""
Base dataset loader abstract class.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterator, Optional, Dict, Any

from app.core.logging import logger
from app.dataset.models import CodeSample, DatasetInfo


class BaseDatasetLoader(ABC):
    """Abstract base class for dataset loaders."""
    
    def __init__(self, data_path: Path, cache_dir: Optional[Path] = None):
        """
        Initialize dataset loader.
        
        Args:
            data_path: Path to dataset file or directory
            cache_dir: Optional cache directory for processed data
        """
        self.data_path = Path(data_path)
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self._validate_paths()
        
        logger.info(f"Initialized {self.__class__.__name__} with path: {self.data_path}")
    
    def _validate_paths(self) -> None:
        """Validate that required paths exist."""
        if not self.data_path.exists():
            raise FileNotFoundError(f"Dataset path not found: {self.data_path}")
        
        if self.cache_dir and not self.cache_dir.exists():
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created cache directory: {self.cache_dir}")
    
    @abstractmethod
    def load(self) -> Iterator[CodeSample]:
        """
        Load dataset samples.
        
        Yields:
            CodeSample: Individual code samples
        """
        pass
    
    @abstractmethod
    def get_info(self) -> DatasetInfo:
        """
        Get dataset information and statistics.
        
        Returns:
            DatasetInfo: Dataset metadata
        """
        pass
    
    def load_batch(self, batch_size: int = 32) -> Iterator[list[CodeSample]]:
        """
        Load dataset in batches.
        
        Args:
            batch_size: Number of samples per batch
            
        Yields:
            List[CodeSample]: Batch of code samples
        """
        batch = []
        for sample in self.load():
            batch.append(sample)
            if len(batch) >= batch_size:
                yield batch
                batch = []
        
        if batch:
            yield batch
    
    def count_samples(self) -> int:
        """
        Count total number of samples.
        
        Returns:
            int: Total sample count
        """
        count = 0
        for _ in self.load():
            count += 1
        return count
    
    def get_sample_by_id(self, sample_id: str) -> Optional[CodeSample]:
        """
        Get specific sample by ID.
        
        Args:
            sample_id: Sample identifier
            
        Returns:
            Optional[CodeSample]: Sample if found, None otherwise
        """
        for sample in self.load():
            if sample.id == sample_id:
                return sample
        return None
