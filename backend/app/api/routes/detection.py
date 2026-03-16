"""
Vulnerability detection API endpoints.
"""

from pathlib import Path
from typing import Optional
import time

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.core.logging import logger
from app.core.config import settings
from app.scanner import VulnerabilityDetector
from app.models.detection import (
    DetectionRequest,
    BatchDetectionRequest,
    DetectionResponse,
    BatchDetectionResponse,
    ModelInfo
)


router = APIRouter(prefix="/detect", tags=["Detection"])

# Global detector instance
detector: Optional[VulnerabilityDetector] = None


def get_detector() -> VulnerabilityDetector:
    """Get or initialize detector."""
    global detector
    
    if detector is None:
        model_path = Path(settings.model_path) / "final_model"
        
        if not model_path.exists():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Model not found. Please train a model first."
            )
        
        detector = VulnerabilityDetector(
            model_path=str(model_path),
            device="cpu",  # Change to "cuda" if GPU available
            use_cache=True
        )
        
        try:
            detector.load()
        except Exception as e:
            logger.error(f"Failed to load detector: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to load model: {str(e)}"
            )
    
    return detector


@router.post(
    "",
    response_model=DetectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Detect vulnerabilities in code"
)
async def detect_vulnerability(request: DetectionRequest) -> DetectionResponse:
    """
    Detect vulnerabilities in source code.
    
    Args:
        request: Detection request with code and language
        
    Returns:
        DetectionResponse: Vulnerability detection result
    """
    logger.info(f"Detection request: language={request.language}, code_length={len(request.code)}")
    
    try:
        det = get_detector()
        result = det.detect(
            code=request.code,
            language=request.language,
            include_explanation=request.include_explanation,
            include_fix=request.include_fix
        )
        return result
    
    except Exception as e:
        logger.error(f"Detection failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Detection failed: {str(e)}"
        )


@router.post(
    "/batch",
    response_model=BatchDetectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Detect vulnerabilities in batch"
)
async def detect_batch(request: BatchDetectionRequest) -> BatchDetectionResponse:
    """
    Detect vulnerabilities in multiple code samples.
    
    Args:
        request: Batch detection request
        
    Returns:
        BatchDetectionResponse: Batch detection results
    """
    logger.info(f"Batch detection request: {len(request.samples)} samples")
    
    start_time = time.time()
    
    try:
        det = get_detector()
        
        codes = [s.code for s in request.samples]
        languages = [s.language for s in request.samples]
        include_explanation = request.samples[0].include_explanation if request.samples else True
        include_fix = request.samples[0].include_fix if request.samples else False
        
        results = det.detect_batch(
            codes=codes,
            languages=languages,
            include_explanation=include_explanation,
            include_fix=include_fix
        )
        
        vulnerable_count = sum(1 for r in results if r.prediction.is_vulnerable)
        safe_count = len(results) - vulnerable_count
        total_time = (time.time() - start_time) * 1000
        
        return BatchDetectionResponse(
            results=results,
            total=len(results),
            vulnerable_count=vulnerable_count,
            safe_count=safe_count,
            total_processing_time_ms=total_time
        )
    
    except Exception as e:
        logger.error(f"Batch detection failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch detection failed: {str(e)}"
        )


@router.get(
    "/model/info",
    response_model=ModelInfo,
    summary="Get model information"
)
async def get_model_info() -> ModelInfo:
    """
    Get information about loaded model.
    
    Returns:
        ModelInfo: Model information
    """
    try:
        det = get_detector()
        info = det.get_info()
        
        return ModelInfo(
            model_name=info.get("model_name", "unknown"),
            model_version=info.get("model_version", "1.0.0"),
            model_path=info.get("model_path", ""),
            is_loaded=info.get("is_ready", False),
            parameters=info.get("parameters", {}),
            supported_languages=["c", "cpp", "python", "javascript", "java", "go"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get model info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get model info: {str(e)}"
        )


@router.post(
    "/cache/clear",
    summary="Clear detection cache"
)
async def clear_cache() -> dict:
    """
    Clear detection result cache.
    
    Returns:
        dict: Confirmation message
    """
    try:
        det = get_detector()
        det.clear_cache()
        return {"message": "Cache cleared successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to clear cache: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear cache: {str(e)}"
        )


@router.post(
    "/model/reload",
    summary="Reload model"
)
async def reload_model() -> dict:
    """
    Reload detection model.
    
    Returns:
        dict: Confirmation message
    """
    global detector
    
    try:
        if detector:
            detector.unload()
            detector = None
        
        # Will be reloaded on next request
        return {"message": "Model unloaded. Will reload on next request."}
    
    except Exception as e:
        logger.error(f"Failed to reload model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reload model: {str(e)}"
        )
