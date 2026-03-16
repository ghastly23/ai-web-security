"""
Hybrid Vulnerability Detector

Combines AST-based pattern matching with ML-based detection for best accuracy.
"""

import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from app.core.logging import logger
from app.analysis.ast_analyzer import ASTAnalyzer
from app.scanner.inference import InferenceEngine


class DetectionMode(Enum):
    """Detection mode"""
    AST_ONLY = "ast_only"
    ML_ONLY = "ml_only"
    HYBRID = "hybrid"


@dataclass
class HybridResult:
    """Hybrid detection result"""
    is_vulnerable: bool
    confidence: float
    vulnerability_type: Optional[str]
    severity: str
    detection_method: str
    ast_findings: List[Dict[str, Any]]
    ml_confidence: Optional[float]
    processing_time_ms: float
    details: Dict[str, Any]


class HybridDetector:
    """
    Hybrid vulnerability detector combining AST and ML approaches.
    
    Detection Strategy:
    1. AST Analysis (Fast, Rule-based)
       - Scans for known dangerous patterns
       - Identifies suspicious code constructs
       
    2. ML Analysis (Intelligent, Context-aware)
       - Deep learning model prediction
       - Considers code context and semantics
       
    3. Fusion (Best of both)
       - Combines AST and ML results
       - Weighted scoring based on confidence
       - Reduces false positives
    """
    
    # Confidence thresholds
    AST_HIGH_CONFIDENCE = 0.9
    ML_HIGH_CONFIDENCE = 0.85
    HYBRID_THRESHOLD = 0.7
    
    # Severity mapping
    SEVERITY_MAP = {
        "buffer_overflow": "critical",
        "command_injection": "critical",
        "sql_injection": "critical",
        "xss": "high",
        "path_traversal": "high",
        "memory_leak": "medium",
        "null_pointer": "medium",
        "hardcoded_credentials": "high",
        "insecure_deserialization": "critical",
    }
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        device: str = "cpu",
        mode: DetectionMode = DetectionMode.HYBRID
    ):
        """
        Initialize hybrid detector.
        
        Args:
            model_path: Path to ML model (None for AST-only)
            device: Device for ML inference
            mode: Detection mode
        """
        self.mode = mode
        self.ast_analyzer = ASTAnalyzer()
        
        # Initialize ML engine if available
        self.ml_engine = None
        self.ml_available = False
        
        if model_path and mode in [DetectionMode.ML_ONLY, DetectionMode.HYBRID]:
            try:
                self.ml_engine = InferenceEngine(model_path, device)
                self.ml_engine.load_model()
                self.ml_available = True
                logger.info(f"Hybrid detector initialized with ML model: {model_path}")
            except Exception as e:
                logger.warning(f"ML model not available: {e}. Falling back to AST-only mode.")
                self.mode = DetectionMode.AST_ONLY
        else:
            logger.info("Hybrid detector initialized in AST-only mode")
    
    def detect(
        self,
        code: str,
        language: str,
        context: Optional[Dict[str, Any]] = None
    ) -> HybridResult:
        """
        Detect vulnerabilities using hybrid approach.
        
        Args:
            code: Source code to analyze
            language: Programming language
            context: Additional context (file path, etc.)
            
        Returns:
            HybridResult: Detection result
        """
        start_time = time.time()
        
        # Run AST analysis
        ast_result = self._run_ast_analysis(code, language)
        
        # Run ML analysis if available
        ml_result = None
        if self.ml_available and self.mode in [DetectionMode.ML_ONLY, DetectionMode.HYBRID]:
            ml_result = self._run_ml_analysis(code)
        
        # Fuse results
        final_result = self._fuse_results(ast_result, ml_result, code, language)
        
        processing_time = (time.time() - start_time) * 1000
        final_result.processing_time_ms = processing_time
        
        logger.info(
            f"Hybrid detection: vulnerable={final_result.is_vulnerable}, "
            f"confidence={final_result.confidence:.2%}, "
            f"method={final_result.detection_method}, "
            f"time={processing_time:.2f}ms"
        )
        
        return final_result
    
    def _run_ast_analysis(self, code: str, language: str) -> Dict[str, Any]:
        """Run AST-based analysis"""
        try:
            analysis = self.ast_analyzer.analyze(code, language)
            
            if not analysis.get("success"):
                return {
                    "success": False,
                    "findings": [],
                    "confidence": 0.0
                }
            
            dangerous_calls = analysis.get("dangerous_calls", [])
            unsafe_patterns = analysis.get("unsafe_patterns", [])
            
            # Calculate AST confidence based on findings
            total_findings = len(dangerous_calls) + len(unsafe_patterns)
            
            if total_findings == 0:
                confidence = 0.0
            elif total_findings == 1:
                confidence = 0.7
            elif total_findings == 2:
                confidence = 0.85
            else:
                confidence = 0.95
            
            return {
                "success": True,
                "findings": dangerous_calls + unsafe_patterns,
                "dangerous_calls": dangerous_calls,
                "unsafe_patterns": unsafe_patterns,
                "confidence": confidence,
                "complexity": analysis.get("complexity", 0)
            }
        
        except Exception as e:
            logger.error(f"AST analysis error: {e}")
            return {
                "success": False,
                "findings": [],
                "confidence": 0.0
            }
    
    def _run_ml_analysis(self, code: str) -> Optional[Dict[str, Any]]:
        """Run ML-based analysis"""
        try:
            prediction, confidence = self.ml_engine.predict(code)
            
            return {
                "success": True,
                "is_vulnerable": bool(prediction),
                "confidence": confidence
            }
        
        except Exception as e:
            logger.error(f"ML analysis error: {e}")
            return None
    
    def _fuse_results(
        self,
        ast_result: Dict[str, Any],
        ml_result: Optional[Dict[str, Any]],
        code: str,
        language: str
    ) -> HybridResult:
        """
        Fuse AST and ML results using weighted scoring.
        
        Fusion Strategy:
        - If AST finds high-confidence vulnerability → Vulnerable
        - If ML predicts high-confidence vulnerability → Vulnerable
        - If both agree → Very high confidence
        - If they disagree → Use weighted average
        """
        
        # Extract AST findings
        ast_findings = ast_result.get("findings", [])
        ast_confidence = ast_result.get("confidence", 0.0)
        ast_vulnerable = len(ast_findings) > 0
        
        # Extract ML prediction
        ml_vulnerable = False
        ml_confidence = None
        
        if ml_result and ml_result.get("success"):
            ml_vulnerable = ml_result.get("is_vulnerable", False)
            ml_confidence = ml_result.get("confidence", 0.0)
        
        # Determine detection method
        if self.mode == DetectionMode.AST_ONLY or ml_result is None:
            detection_method = "ast_only"
            is_vulnerable = ast_vulnerable
            final_confidence = ast_confidence
        
        elif self.mode == DetectionMode.ML_ONLY:
            detection_method = "ml_only"
            is_vulnerable = ml_vulnerable
            final_confidence = ml_confidence
        
        else:  # HYBRID mode
            detection_method = "hybrid"
            
            # Both agree on vulnerable
            if ast_vulnerable and ml_vulnerable:
                is_vulnerable = True
                # Boost confidence when both agree
                final_confidence = min(0.98, (ast_confidence + ml_confidence) / 2 + 0.1)
            
            # Both agree on safe
            elif not ast_vulnerable and not ml_vulnerable:
                is_vulnerable = False
                final_confidence = 1.0 - ((1.0 - ast_confidence) + (1.0 - ml_confidence)) / 2
            
            # AST says vulnerable, ML says safe
            elif ast_vulnerable and not ml_vulnerable:
                # Trust AST if high confidence
                if ast_confidence >= self.AST_HIGH_CONFIDENCE:
                    is_vulnerable = True
                    final_confidence = ast_confidence * 0.9
                else:
                    # Weighted average favoring ML
                    is_vulnerable = False
                    final_confidence = (ast_confidence * 0.3 + (1.0 - ml_confidence) * 0.7)
            
            # ML says vulnerable, AST says safe
            else:  # ml_vulnerable and not ast_vulnerable
                # Trust ML if high confidence
                if ml_confidence >= self.ML_HIGH_CONFIDENCE:
                    is_vulnerable = True
                    final_confidence = ml_confidence * 0.9
                else:
                    # Weighted average
                    is_vulnerable = ml_confidence > 0.6
                    final_confidence = ml_confidence * 0.8
        
        # Determine vulnerability type from AST findings
        vulnerability_type = None
        if ast_findings:
            # Use the first finding's type
            vulnerability_type = ast_findings[0].get("vulnerability_type")
        
        # Determine severity
        severity = self.SEVERITY_MAP.get(vulnerability_type, "medium") if vulnerability_type else "low"
        
        # Build details
        details = {
            "ast_analysis": {
                "findings_count": len(ast_findings),
                "confidence": ast_confidence,
                "vulnerable": ast_vulnerable
            }
        }
        
        if ml_result:
            details["ml_analysis"] = {
                "confidence": ml_confidence,
                "vulnerable": ml_vulnerable
            }
        
        return HybridResult(
            is_vulnerable=is_vulnerable,
            confidence=final_confidence,
            vulnerability_type=vulnerability_type,
            severity=severity,
            detection_method=detection_method,
            ast_findings=ast_findings,
            ml_confidence=ml_confidence,
            processing_time_ms=0.0,  # Will be set by caller
            details=details
        )
    
    def detect_batch(
        self,
        codes: List[str],
        languages: List[str]
    ) -> List[HybridResult]:
        """Detect vulnerabilities in batch"""
        if len(codes) != len(languages):
            raise ValueError("Number of codes and languages must match")
        
        results = []
        for code, language in zip(codes, languages):
            try:
                result = self.detect(code, language)
                results.append(result)
            except Exception as e:
                logger.error(f"Batch detection error: {e}")
                continue
        
        return results
    
    def get_info(self) -> Dict[str, Any]:
        """Get detector information"""
        info = {
            "mode": self.mode.value,
            "ml_available": self.ml_available,
            "ast_enabled": True
        }
        
        if self.ml_available and self.ml_engine:
            info["ml_info"] = self.ml_engine.get_model_info()
        
        return info
    
    def set_mode(self, mode: DetectionMode) -> None:
        """Change detection mode"""
        if mode in [DetectionMode.ML_ONLY, DetectionMode.HYBRID] and not self.ml_available:
            logger.warning("ML not available, cannot switch to ML mode")
            return
        
        self.mode = mode
        logger.info(f"Detection mode changed to: {mode.value}")
