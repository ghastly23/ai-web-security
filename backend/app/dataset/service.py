"""
Dataset service for managing dataset operations.
"""

from pathlib import Path
from typing import Optional, List, Dict, Any

from app.core.logging import logger
from app.dataset.loaders import BigVulLoader, DevignLoader, BaseDatasetLoader
from app.dataset.preprocessing import DataValidator, DataCleaner
from app.dataset.models import CodeSample, DatasetInfo, DatasetStats


class DatasetService:
    """Service for dataset management and preprocessing."""
    
    SUPPORTED_DATASETS = {
        "bigvul": BigVulLoader,
        "devign": DevignLoader
    }
    
    def __init__(self, data_dir: Path, cache_dir: Path):
        """
        Initialize dataset service.
        
        Args:
            data_dir: Directory containing raw datasets
            cache_dir: Directory for cached processed data
        """
        self.data_dir = Path(data_dir)
        self.cache_dir = Path(cache_dir)
        self.validator = DataValidator()
        self.cleaner = DataCleaner()
        
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"DatasetService initialized with data_dir: {self.data_dir}")
    
    def load_dataset(
        self,
        dataset_name: str,
        dataset_path: Optional[Path] = None
    ) -> BaseDatasetLoader:
        """
        Load a dataset by name.
        
        Args:
            dataset_name: Name of dataset (bigvul, devign)
            dataset_path: Optional custom path to dataset file
            
        Returns:
            BaseDatasetLoader: Dataset loader instance
        """
        dataset_name = dataset_name.lower()
        
        if dataset_name not in self.SUPPORTED_DATASETS:
            raise ValueError(f"Unsupported dataset: {dataset_name}")
        
        if dataset_path is None:
            dataset_path = self.data_dir / f"{dataset_name}.json"
        
        loader_class = self.SUPPORTED_DATASETS[dataset_name]
        loader = loader_class(dataset_path, self.cache_dir)
        
        logger.info(f"Loaded dataset: {dataset_name}")
        return loader
    
    def get_dataset_info(self, dataset_name: str) -> DatasetInfo:
        """
        Get dataset information.
        
        Args:
            dataset_name: Name of dataset
            
        Returns:
            DatasetInfo: Dataset metadata
        """
        loader = self.load_dataset(dataset_name)
        return loader.get_info()
    
    def preprocess_samples(
        self,
        samples: List[CodeSample],
        clean: bool = True,
        validate: bool = True
    ) -> List[CodeSample]:
        """
        Preprocess code samples.
        
        Args:
            samples: List of code samples
            clean: Whether to clean code
            validate: Whether to validate samples
            
        Returns:
            List[CodeSample]: Preprocessed samples
        """
        logger.info(f"Preprocessing {len(samples)} samples")
        
        if validate:
            samples, invalid = self.validator.validate_batch(samples)
            if invalid:
                logger.warning(f"Filtered out {len(invalid)} invalid samples")
        
        if clean:
            for sample in samples:
                sample.code = self.cleaner.clean_code(sample.code, sample.language)
        
        logger.info(f"Preprocessing complete: {len(samples)} samples")
        return samples
    
    def calculate_statistics(self, samples: List[CodeSample]) -> DatasetStats:
        """
        Calculate dataset statistics.
        
        Args:
            samples: List of code samples
            
        Returns:
            DatasetStats: Dataset statistics
        """
        total = len(samples)
        vulnerable = sum(1 for s in samples if s.is_vulnerable)
        safe = total - vulnerable
        
        lang_dist: Dict[str, int] = {}
        vuln_dist: Dict[str, int] = {}
        sev_dist: Dict[str, int] = {}
        code_lengths = []
        
        for sample in samples:
            lang_dist[sample.language] = lang_dist.get(sample.language, 0) + 1
            code_lengths.append(len(sample.code))
            
            if sample.is_vulnerable:
                if sample.vulnerability_type:
                    vtype = sample.vulnerability_type.value
                    vuln_dist[vtype] = vuln_dist.get(vtype, 0) + 1
                
                if sample.severity:
                    sev = sample.severity.value
                    sev_dist[sev] = sev_dist.get(sev, 0) + 1
        
        avg_length = sum(code_lengths) / len(code_lengths) if code_lengths else 0
        
        return DatasetStats(
            total_samples=total,
            vulnerable_count=vulnerable,
            safe_count=safe,
            language_distribution=lang_dist,
            vulnerability_distribution=vuln_dist,
            severity_distribution=sev_dist,
            avg_code_length=avg_length,
            min_code_length=min(code_lengths) if code_lengths else 0,
            max_code_length=max(code_lengths) if code_lengths else 0
        )
    
    def export_samples(
        self,
        samples: List[CodeSample],
        output_path: Path,
        format: str = "jsonl"
    ) -> None:
        """
        Export samples to file.
        
        Args:
            samples: List of code samples
            output_path: Output file path
            format: Export format (jsonl, json)
        """
        import json
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if format == "jsonl":
            with open(output_path, "w", encoding="utf-8") as f:
                for sample in samples:
                    f.write(sample.model_dump_json() + "\n")
        
        elif format == "json":
            with open(output_path, "w", encoding="utf-8") as f:
                data = [sample.model_dump() for sample in samples]
                json.dump(data, f, indent=2)
        
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Exported {len(samples)} samples to {output_path}")
