"""
BigVul dataset loader.
BigVul is a large-scale vulnerability dataset with real-world C/C++ vulnerabilities.
"""

import json
import csv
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


class BigVulLoader(BaseDatasetLoader):
    """Loader for BigVul dataset."""
    
    DATASET_NAME = "BigVul"
    DATASET_VERSION = "1.0"
    SUPPORTED_FORMATS = [".json", ".jsonl", ".csv"]
    
    def __init__(self, data_path: Path, cache_dir: Path = None):
        """
        Initialize BigVul dataset loader.
        
        Args:
            data_path: Path to BigVul dataset file
            cache_dir: Optional cache directory
        """
        super().__init__(data_path, cache_dir)
        self._format = self._detect_format()
        logger.info(f"Detected BigVul format: {self._format}")
    
    def _detect_format(self) -> str:
        """Detect dataset file format."""
        suffix = self.data_path.suffix.lower()
        if suffix not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {suffix}")
        return suffix
    
    def load(self) -> Iterator[CodeSample]:
        """
        Load BigVul dataset samples.
        
        Yields:
            CodeSample: Individual vulnerability samples
        """
        logger.info(f"Loading BigVul dataset from: {self.data_path}")
        
        if self._format == ".json":
            yield from self._load_json()
        elif self._format == ".jsonl":
            yield from self._load_jsonl()
        elif self._format == ".csv":
            yield from self._load_csv()
    
    def _load_json(self) -> Iterator[CodeSample]:
        """Load from JSON format."""
        with open(self.data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
            if isinstance(data, list):
                samples = data
            elif isinstance(data, dict) and "samples" in data:
                samples = data["samples"]
            else:
                samples = [data]
            
            for idx, item in enumerate(samples):
                try:
                    yield self._parse_sample(item, idx)
                except Exception as e:
                    logger.warning(f"Failed to parse sample {idx}: {e}")
                    continue
    
    def _load_jsonl(self) -> Iterator[CodeSample]:
        """Load from JSONL format."""
        with open(self.data_path, "r", encoding="utf-8") as f:
            for idx, line in enumerate(f):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                    yield self._parse_sample(item, idx)
                except Exception as e:
                    logger.warning(f"Failed to parse line {idx}: {e}")
                    continue
    
    def _load_csv(self) -> Iterator[CodeSample]:
        """Load from CSV format."""
        with open(self.data_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader):
                try:
                    yield self._parse_sample(row, idx)
                except Exception as e:
                    logger.warning(f"Failed to parse row {idx}: {e}")
                    continue
    
    def _parse_sample(self, item: Dict[str, Any], idx: int) -> CodeSample:
        """
        Parse raw sample into CodeSample model.
        
        Args:
            item: Raw sample data
            idx: Sample index
            
        Returns:
            CodeSample: Parsed code sample
        """
        sample_id = str(item.get("id", f"bigvul_{idx}"))
        code = item.get("func", item.get("code", ""))
        is_vulnerable = bool(int(item.get("target", item.get("vulnerable", 0))))
        
        language = "c"
        if "lang" in item:
            language = item["lang"].lower()
        elif "++" in code or "std::" in code:
            language = "cpp"
        
        vuln_type = self._map_vulnerability_type(item.get("cwe", ""))
        severity = self._map_severity(item.get("severity", ""))
        
        return CodeSample(
            id=sample_id,
            code=code,
            language=language,
            is_vulnerable=is_vulnerable,
            vulnerability_type=vuln_type if is_vulnerable else None,
            severity=severity if is_vulnerable else None,
            cwe_id=item.get("cwe"),
            description=item.get("description"),
            metadata={
                "project": item.get("project"),
                "commit_id": item.get("commit_id"),
                "file_name": item.get("file_name"),
                "dataset": "BigVul"
            }
        )
    
    def _map_vulnerability_type(self, cwe: str) -> Optional[VulnerabilityType]:
        """Map CWE to vulnerability type."""
        if not cwe:
            return VulnerabilityType.OTHER
        
        cwe_mapping = {
            "CWE-89": VulnerabilityType.SQL_INJECTION,
            "CWE-78": VulnerabilityType.COMMAND_INJECTION,
            "CWE-22": VulnerabilityType.PATH_TRAVERSAL,
            "CWE-120": VulnerabilityType.BUFFER_OVERFLOW,
            "CWE-79": VulnerabilityType.XSS,
            "CWE-502": VulnerabilityType.INSECURE_DESERIALIZATION,
            "CWE-798": VulnerabilityType.HARDCODED_SECRET,
            "CWE-401": VulnerabilityType.MEMORY_LEAK,
            "CWE-476": VulnerabilityType.NULL_POINTER,
            "CWE-362": VulnerabilityType.RACE_CONDITION,
        }
        
        return cwe_mapping.get(cwe, VulnerabilityType.OTHER)
    
    def _map_severity(self, severity: str) -> SeverityLevel:
        """Map severity string to enum."""
        severity_map = {
            "critical": SeverityLevel.CRITICAL,
            "high": SeverityLevel.HIGH,
            "medium": SeverityLevel.MEDIUM,
            "low": SeverityLevel.LOW,
        }
        return severity_map.get(severity.lower(), SeverityLevel.MEDIUM)
    
    def get_info(self) -> DatasetInfo:
        """Get BigVul dataset information."""
        logger.info("Calculating BigVul dataset statistics...")
        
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
            source="BigVul Dataset"
        )
