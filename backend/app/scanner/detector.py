"""
Main vulnerability detector service.
"""

import time
import uuid
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from app.core.logging import logger
from app.scanner.inference import InferenceEngine
from app.scanner.explainer import VulnerabilityExplainer
from app.scanner.cache import DetectionCache
from app.models.detection import (
    VulnerabilityPrediction,
    DetectionResponse
)


class VulnerabilityDetector:
    """Main service for vulnerability detection."""
    
    def __init__(
        self,
        model_path: str,
        device: str = "cpu",
        use_cache: bool = True
    ):
        """
        Initialize vulnerability detector.
        
        Args:
            model_path: Path to trained model
            device: Device for inference (cpu/cuda)
            use_cache: Enable result caching
        """
        self.model_path = model_path
        self.device = device
        self.use_cache = use_cache
        
        # Initialize components
        self.engine = InferenceEngine(model_path, device)
        self.explainer = VulnerabilityExplainer()
        self.cache = DetectionCache() if use_cache else None
        
        self._is_ready = False
        self.model_version = "1.0.0"
        
        logger.info(f"VulnerabilityDetector initialized: model={model_path}, device={device}")
    
    def load(self) -> None:
        """Load model and prepare for inference."""
        if self._is_ready:
            logger.warning("Detector already loaded")
            return
        
        logger.info("Loading detector...")
        self.engine.load_model()
        self._is_ready = True
        logger.info("Detector ready")
    
    def detect(
        self,
        code: str,
        language: str,
        include_explanation: bool = True,
        include_fix: bool = False
    ) -> DetectionResponse:
        """
        Detect vulnerabilities in code.
        
        Args:
            code: Source code
            language: Programming language
            include_explanation: Include vulnerability explanation
            include_fix: Include fix suggestion
            
        Returns:
            DetectionResponse: Detection result
        """
        if not self._is_ready:
            raise RuntimeError("Detector not loaded. Call load() first.")
        
        start_time = time.time()
        
        # Check cache
        if self.cache:
            cached = self.cache.get(code, language)
            if cached:
                logger.info("Returning cached result")
                return DetectionResponse(**cached)
        
        # Predict
        prediction, confidence = self.engine.predict(code)
        is_vulnerable = bool(prediction)
        
        # Generate explanation
        explanation_data = None
        if include_explanation:
            explanation_data = self.explainer.explain(code, is_vulnerable, confidence)
        
        # Generate fix suggestion
        fix_suggestion = None
        if include_fix and is_vulnerable and explanation_data:
            fix_suggestion = self.explainer.suggest_fix(
                code,
                explanation_data.get("vulnerability_type")
            )
        
        # Build prediction
        vuln_prediction = VulnerabilityPrediction(
            is_vulnerable=is_vulnerable,
            confidence=confidence,
            vulnerability_type=explanation_data.get("vulnerability_type") if explanation_data else None,
            severity=explanation_data.get("severity") if explanation_data else None,
            explanation=explanation_data.get("explanation") if explanation_data else None,
            suggested_fix=fix_suggestion
        )
        
        # Build response
        processing_time = (time.time() - start_time) * 1000
        
        response = DetectionResponse(
            code_id=str(uuid.uuid4()),
            prediction=vuln_prediction,
            language=language,
            analyzed_at=datetime.utcnow(),
            model_version=self.model_version,
            processing_time_ms=processing_time
        )
        
        # Cache result
        if self.cache:
            self.cache.set(code, language, response.model_dump())
        
        logger.info(
            f"Detection complete: vulnerable={is_vulnerable}, "
            f"confidence={confidence:.2%}, time={processing_time:.2f}ms"
        )
        
        return response
    
    def detect_batch(
        self,
        codes: List[str],
        languages: List[str],
        include_explanation: bool = True,
        include_fix: bool = False
    ) -> List[DetectionResponse]:
        """
        Detect vulnerabilities in batch.
        
        Args:
            codes: List of source codes
            languages: List of programming languages
            include_explanation: Include explanations
            include_fix: Include fix suggestions
            
        Returns:
            List[DetectionResponse]: Detection results
        """
        if not self._is_ready:
            raise RuntimeError("Detector not loaded. Call load() first.")
        
        if len(codes) != len(languages):
            raise ValueError("Number of codes and languages must match")
        
        logger.info(f"Batch detection: {len(codes)} samples")
        
        results = []
        for code, language in zip(codes, languages):
            try:
                result = self.detect(code, language, include_explanation, include_fix)
                results.append(result)
            except Exception as e:
                logger.error(f"Batch detection error: {e}")
                # Continue with other samples
                continue
        
        return results
    
    def get_info(self) -> dict:
        """Get detector information."""
        info = {
            "is_ready": self._is_ready,
            "model_version": self.model_version,
            "model_path": self.model_path,
            "device": self.device,
            "use_cache": self.use_cache
        }
        
        if self._is_ready:
            info.update(self.engine.get_model_info())
        
        if self.cache:
            info["cache_stats"] = self.cache.get_stats()
        
        return info
    
    def clear_cache(self) -> None:
        """Clear detection cache."""
        if self.cache:
            self.cache.clear()
            logger.info("Cache cleared")
    
    def unload(self) -> None:
        """Unload model from memory."""
        if self._is_ready:
            self.engine.unload_model()
            self._is_ready = False
            logger.info("Detector unloaded")
