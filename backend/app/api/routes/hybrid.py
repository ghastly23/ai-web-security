"""
Hybrid Detection API Routes
"""

from pathlib import Path
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

from app.scanner.hybrid_detector import HybridDetector, DetectionMode
from app.core.logging import logger

router = APIRouter(prefix="/hybrid", tags=["Hybrid Detection"])

# Initialize hybrid detector
hybrid_detector = HybridDetector(
    model_path="model_weights/final_model" if Path("model_weights/final_model").exists() else None,
    device="cpu",
    mode=DetectionMode.HYBRID
)


class HybridDetectionRequest(BaseModel):
    """Hybrid detection request"""
    code: str = Field(..., description="Source code to analyze")
    language: str = Field(..., description="Programming language")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class DetectionModeRequest(BaseModel):
    """Detection mode change request"""
    mode: str = Field(..., description="Detection mode: ast_only, ml_only, or hybrid")


@router.post("/detect")
async def detect_vulnerabilities(request: HybridDetectionRequest) -> Dict[str, Any]:
    """
    Detect vulnerabilities using hybrid approach
    
    Combines AST pattern matching with ML-based detection for best accuracy.
    """
    try:
        logger.info(f"Hybrid detection for {request.language} code")
        
        result = hybrid_detector.detect(
            code=request.code,
            language=request.language,
            context=request.context
        )
        
        return {
            "success": True,
            "is_vulnerable": result.is_vulnerable,
            "confidence": result.confidence,
            "vulnerability_type": result.vulnerability_type,
            "severity": result.severity,
            "detection_method": result.detection_method,
            "ast_findings": result.ast_findings,
            "ml_confidence": result.ml_confidence,
            "processing_time_ms": result.processing_time_ms,
            "details": result.details
        }
    
    except Exception as e:
        logger.error(f"Hybrid detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/info")
async def get_detector_info() -> Dict[str, Any]:
    """
    Get hybrid detector information
    
    Returns current mode, ML availability, and configuration.
    """
    try:
        info = hybrid_detector.get_info()
        return {
            "success": True,
            "detector_info": info
        }
    
    except Exception as e:
        logger.error(f"Error getting detector info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mode")
async def set_detection_mode(request: DetectionModeRequest) -> Dict[str, Any]:
    """
    Change detection mode
    
    Modes:
    - ast_only: Fast rule-based detection
    - ml_only: ML-based detection (requires trained model)
    - hybrid: Combined AST + ML (best accuracy)
    """
    try:
        mode_map = {
            "ast_only": DetectionMode.AST_ONLY,
            "ml_only": DetectionMode.ML_ONLY,
            "hybrid": DetectionMode.HYBRID
        }
        
        if request.mode not in mode_map:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid mode. Must be one of: {list(mode_map.keys())}"
            )
        
        new_mode = mode_map[request.mode]
        hybrid_detector.set_mode(new_mode)
        
        return {
            "success": True,
            "message": f"Detection mode changed to: {request.mode}",
            "current_mode": request.mode
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error changing mode: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/modes")
async def get_available_modes() -> Dict[str, Any]:
    """
    Get available detection modes
    
    Returns list of supported modes and their descriptions.
    """
    return {
        "success": True,
        "modes": [
            {
                "name": "ast_only",
                "description": "Fast rule-based pattern matching",
                "requires_ml": False,
                "speed": "fast",
                "accuracy": "good"
            },
            {
                "name": "ml_only",
                "description": "ML-based deep learning detection",
                "requires_ml": True,
                "speed": "medium",
                "accuracy": "very good"
            },
            {
                "name": "hybrid",
                "description": "Combined AST + ML detection",
                "requires_ml": True,
                "speed": "medium",
                "accuracy": "excellent"
            }
        ],
        "current_mode": hybrid_detector.mode.value,
        "ml_available": hybrid_detector.ml_available
    }
