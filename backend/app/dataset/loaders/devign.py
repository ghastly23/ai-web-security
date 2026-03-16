"""
Devign dataset loader.
Devign contains C code samples with various vulnerability types.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Iterator, Dict, Any, Optional

from app.core.logging import logger
from app.dataset.loaders.base import BaseDatasetLoader
from app.dataset.models import (
    CodeSample,
    DatasetInfo,
    VulnerabilityType,
    SeverityLevel
)


class DevignLoader(BaseDatasetLoader):
    """Loader for Devign dataset."""
    
    DATASET_NAME = "Devign"
    DATASET_VERSION = "1.0"
    
    def __init__(self, data_path: Path, cache_dir: Path = None):
        """
        Initialize Devign dataset loader.
        
        Args:
            data_path: Path to Devign dataset file (JSON)
            cache_dir: Optional cache directory
        """
        super().__init__(data_path, cache_dir)
        
        if self.data_path.suffix.lower() != ".json":
            raise ValueError("Devign dataset must be in JSON format")
    
    def load(self) -> Iterator[CodeSample]:
        """
        Load Devign dataset samples.
        
        Yields:
            CodeSample: Individual vulnerability samples
        """
        logger.info(f"Loading Devign dataset from: {self.data_path}")
        
        with open(self.data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            if isinstance(data, list):
                samples = data
            elif isinstance(data, dict):
                samples = data.get("data", data.get("samples", [data]))
            else:
                samples = []
            
            for idx, item in enumerate(samples):
                try:
                    yield self._parse_sample(item, idx)
                except Exception as e:
                    logger.warning(f"Failed to parse Devign sample {idx}: {e}")
                    continue
    
    def _parse_sample(self, item: Dict[str, Any], idx: int) -> CodeSample:
        """
        Parse raw Devign sample into CodeSample model.
        
        Args:
            item: Raw sample data
            idx: Sample index
            
        Returns:
            CodeSample: Parsed code sample
        """
        sample_id = str(item.get("id", f"devign_{idx}"))
        code = item.get("func", item.get("code", ""))
        is_vulnerable = bool(item.get("target", 0))
        
        project = item.get("project", "")
        vuln_type = self._infer_vulnerability_type(code, project)
        
        return CodeSample(
            id=sample_id,
            code=code,
            language="c",
            is_vulnerable=is_vulnerable,
            vulnerability_type=vuln_type if is_vulnerable else None,
            severity=SeverityLevel.MEDIUM if is_vulnerable else None,
            cwe_id=None,
            description=None,
            metadata={
                "project": project,
                "commit_id": item.get("commit_id"),
                "dataset": "Devign"
            }
        )
    
    def _infer_vulnerability_type(
        self,
        code: str,
        project: str
    ) -> VulnerabilityType:
        """
        Infer vulnerability type from code patterns.
        
        Args:
            code: Source code
            project: Project name
            
        Returns:
            VulnerabilityType: Inferred vulnerability type
        """
        code_lower = code.lower()
        
        if "strcpy" in code_lower or "strcat" in code_lower or "sprintf" in code_lower:
            return VulnerabilityType.BUFFER_OVERFLOW
        elif "malloc" in code_lower and "free" not in code_lower:
            return VulnerabilityType.MEMORY_LEAK
        elif "null" in code_lower and ("*" in code or "->" in code):
            return VulnerabilityType.NULL_POINTER
        elif "system(" in code_lower or "exec" in code_lower:
            return VulnerabilityType.COMMAND_INJECTION
        elif "fopen" in code_lower or "open(" in code_lower:
            return VulnerabilityType.PATH_TRAVERSAL
        else:
            return VulnerabilityType.OTHER
    
    def get_info(self) -> DatasetInfo:
        """Get Devign dataset information."""
        logger.info("Calculating Devign dataset statistics...")
        
        total = 0
        vulnerable = 0
        languages = set()
        vuln_types: Dict[str, int] = {}
        
        for sample in self.load():
            total += 1
            if sample.is_vulnerable:
                vulnerable += 1
                if sample.vulnerability_type:
                    vuln_types[sample.vulnerability_type.value] = \
                        vuln_types.get(sample.vulnerability_type.value, 0) + 1
            languages.add(sample.language)
        
        return DatasetInfo(
            name=self.DATASET_NAME,
            version=self.DATASET_VERSION,
            total_samples=total,
            vulnerable_samples=vulnerable,
            safe_samples=total - vulnerable,
            languages=sorted(list(languages)),
            vulnerability_types=vuln_types,
            created_at=datetime.utcnow(),
            source="Devign Dataset"
        )
