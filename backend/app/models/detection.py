"""
Detection models for API responses.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class VulnerabilityPrediction(BaseModel):
    """Model for vulnerability prediction result."""
    
    is_vulnerable: bool = Field(..., description="Whether code is vulnerable")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence")
    vulnerability_type: Optional[str] = Field(None, description="Type of vulnerability")
    severity: Optional[str] = Field(None, description="Severity level")
    explanation: Optional[str] = Field(None, description="Vulnerability explanation")
    suggested_fix: Optional[str] = Field(None, description="Suggested fix")
    line_numbers: Optional[List[int]] = Field(None, description="Affected line numbers")


class DetectionRequest(BaseModel):
    """Request model for vulnerability detection."""
    
    code: str = Field(..., min_length=10, description="Source code to analyze")
    language: str = Field(..., description="Programming language")
    include_explanation: bool = Field(True, description="Include vulnerability explanation")
    include_fix: bool = Field(False, description="Include fix suggestion")


class BatchDetectionRequest(BaseModel):
    """Request model for batch detection."""
    
    samples: List[DetectionRequest] = Field(..., min_items=1, max_items=100)


class DetectionResponse(BaseModel):
    """Response model for vulnerability detection."""
    
    code_id: str = Field(..., description="Unique code identifier")
    prediction: VulnerabilityPrediction
    language: str
    analyzed_at: datetime
    model_version: str
    processing_time_ms: float


class BatchDetectionResponse(BaseModel):
    """Response model for batch detection."""
    
    results: List[DetectionResponse]
    total: int
    vulnerable_count: int
    safe_count: int
    total_processing_time_ms: float


class ModelInfo(BaseModel):
    """Model information."""
    
    model_name: str
    model_version: str
    model_path: str
    is_loaded: bool
    parameters: Dict[str, int]
    supported_languages: List[str]
    accuracy: Optional[float] = None
    f1_score: Optional[float] = None
