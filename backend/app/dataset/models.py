"""
Data models for vulnerability datasets.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List

from pydantic import BaseModel, Field, field_validator


class VulnerabilityType(str, Enum):
    """Enumeration of vulnerability types."""
    
    SQL_INJECTION = "sql_injection"
    COMMAND_INJECTION = "command_injection"
    PATH_TRAVERSAL = "path_traversal"
    BUFFER_OVERFLOW = "buffer_overflow"
    XSS = "xss"
    INSECURE_DESERIALIZATION = "insecure_deserialization"
    HARDCODED_SECRET = "hardcoded_secret"
    MEMORY_LEAK = "memory_leak"
    NULL_POINTER = "null_pointer"
    RACE_CONDITION = "race_condition"
    OTHER = "other"


class SeverityLevel(str, Enum):
    """Severity classification."""
    
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class CodeSample(BaseModel):
    """Model for code sample with vulnerability information."""
    
    id: str = Field(..., description="Unique identifier")
    code: str = Field(..., description="Source code content")
    language: str = Field(..., description="Programming language")
    is_vulnerable: bool = Field(..., description="Whether code is vulnerable")
    vulnerability_type: Optional[VulnerabilityType] = Field(None, description="Type of vulnerability")
    severity: Optional[SeverityLevel] = Field(None, description="Severity level")
    cwe_id: Optional[str] = Field(None, description="CWE identifier")
    description: Optional[str] = Field(None, description="Vulnerability description")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        """Validate code is not empty."""
        if not v or not v.strip():
            raise ValueError("Code cannot be empty")
        return v
    
    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        """Validate and normalize language."""
        supported = {"python", "javascript", "java", "c", "cpp", "go", "php", "ruby"}
        lang = v.lower().strip()
        if lang == "c++":
            lang = "cpp"
        if lang not in supported:
            raise ValueError(f"Unsupported language: {v}")
        return lang


class DatasetInfo(BaseModel):
    """Dataset information and statistics."""
    
    name: str
    version: str
    total_samples: int
    vulnerable_samples: int
    safe_samples: int
    languages: List[str]
    vulnerability_types: Dict[str, int]
    created_at: datetime
    source: str
    
    @property
    def vulnerability_ratio(self) -> float:
        """Calculate ratio of vulnerable to total samples."""
        if self.total_samples == 0:
            return 0.0
        return self.vulnerable_samples / self.total_samples


class DatasetStats(BaseModel):
    """Detailed dataset statistics."""
    
    total_samples: int
    vulnerable_count: int
    safe_count: int
    language_distribution: Dict[str, int]
    vulnerability_distribution: Dict[str, int]
    severity_distribution: Dict[str, int]
    avg_code_length: float
    min_code_length: int
    max_code_length: int
