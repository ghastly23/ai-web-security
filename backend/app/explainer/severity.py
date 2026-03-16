"""
Severity assessment engine for vulnerabilities.
"""

from typing import Dict, Any, Optional
from enum import Enum

from app.core.logging import logger


class SeverityLevel(str, Enum):
    """Severity levels."""
    
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class SeverityAssessor:
    """Assess vulnerability severity based on multiple factors."""
    
    # Base severity scores
    BASE_SCORES = {
        "buffer_overflow": 8.5,
        "command_injection": 9.5,
        "sql_injection": 9.0,
        "xss": 6.5,
        "path_traversal": 7.5,
        "memory_leak": 5.0,
        "null_pointer": 5.5,
        "hardcoded_secret": 8.0,
        "insecure_deserialization": 9.0,
        "race_condition": 6.0
    }
    
    def __init__(self):
        """Initialize severity assessor."""
        logger.info("SeverityAssessor initialized")
    
    def assess(
        self,
        vulnerability_type: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Assess vulnerability severity.
        
        Args:
            vulnerability_type: Type of vulnerability
            context: Additional context (confidence, location, etc.)
            
        Returns:
            Dict: Severity assessment
        """
        # Get base score
        base_score = self.BASE_SCORES.get(vulnerability_type, 5.0)
        
        # Adjust based on context
        adjusted_score = self._adjust_score(base_score, context or {})
        
        # Determine severity level
        severity = self._score_to_severity(adjusted_score)
        
        # Calculate CVSS-like metrics
        metrics = self._calculate_metrics(vulnerability_type, adjusted_score)
        
        return {
            "severity": severity.value,
            "score": round(adjusted_score, 1),
            "base_score": base_score,
            "metrics": metrics,
            "risk_level": self._get_risk_level(adjusted_score)
        }
    
    def _adjust_score(self, base_score: float, context: Dict[str, Any]) -> float:
        """Adjust score based on context."""
        score = base_score
        
        # Adjust for confidence
        confidence = context.get("confidence", 1.0)
        if confidence < 0.7:
            score *= 0.9  # Reduce if low confidence
        
        # Adjust for location
        if context.get("in_production_code"):
            score *= 1.1  # Increase if in production
        
        if context.get("in_test_code"):
            score *= 0.8  # Reduce if in test code
        
        # Adjust for exposure
        if context.get("publicly_accessible"):
            score *= 1.2  # Increase if publicly accessible
        
        # Adjust for authentication
        if context.get("requires_authentication"):
            score *= 0.9  # Reduce if authentication required
        
        # Adjust for user input
        if context.get("uses_user_input"):
            score *= 1.1  # Increase if uses user input
        
        # Cap at 10.0
        return min(score, 10.0)
    
    def _score_to_severity(self, score: float) -> SeverityLevel:
        """Convert score to severity level."""
        if score >= 9.0:
            return SeverityLevel.CRITICAL
        elif score >= 7.0:
            return SeverityLevel.HIGH
        elif score >= 4.0:
            return SeverityLevel.MEDIUM
        elif score >= 2.0:
            return SeverityLevel.LOW
        else:
            return SeverityLevel.INFO
    
    def _calculate_metrics(
        self,
        vulnerability_type: str,
        score: float
    ) -> Dict[str, str]:
        """Calculate CVSS-like metrics."""
        # Simplified CVSS metrics
        metrics = {
            "attack_vector": "network",
            "attack_complexity": "low",
            "privileges_required": "none",
            "user_interaction": "none",
            "scope": "unchanged",
            "confidentiality_impact": "high",
            "integrity_impact": "high",
            "availability_impact": "high"
        }
        
        # Adjust based on vulnerability type
        if vulnerability_type in ["xss", "path_traversal"]:
            metrics["attack_complexity"] = "medium"
            metrics["user_interaction"] = "required"
        
        if vulnerability_type in ["memory_leak", "null_pointer"]:
            metrics["confidentiality_impact"] = "none"
            metrics["integrity_impact"] = "low"
            metrics["availability_impact"] = "high"
        
        if vulnerability_type == "hardcoded_secret":
            metrics["attack_vector"] = "local"
            metrics["privileges_required"] = "low"
        
        return metrics
    
    def _get_risk_level(self, score: float) -> str:
        """Get risk level description."""
        if score >= 9.0:
            return "Critical - Immediate action required"
        elif score >= 7.0:
            return "High - Should be fixed soon"
        elif score >= 4.0:
            return "Medium - Should be addressed"
        elif score >= 2.0:
            return "Low - Consider fixing"
        else:
            return "Informational - No immediate action needed"
    
    def compare_severities(
        self,
        severity1: str,
        severity2: str
    ) -> int:
        """
        Compare two severity levels.
        
        Args:
            severity1: First severity
            severity2: Second severity
            
        Returns:
            int: -1 if severity1 < severity2, 0 if equal, 1 if severity1 > severity2
        """
        order = {
            "critical": 4,
            "high": 3,
            "medium": 2,
            "low": 1,
            "info": 0
        }
        
        score1 = order.get(severity1.lower(), 0)
        score2 = order.get(severity2.lower(), 0)
        
        if score1 < score2:
            return -1
        elif score1 > score2:
            return 1
        else:
            return 0
