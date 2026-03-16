"""
Code feature extraction for enhanced detection.
"""

from typing import Dict, Any, List
import re

from app.core.logging import logger
from app.analysis.parser import CodeParser
from app.analysis.ast_analyzer import ASTAnalyzer


class FeatureExtractor:
    """Extract features from code for ML models."""
    
    def __init__(self):
        """Initialize feature extractor."""
        self.parser = CodeParser()
        self.analyzer = ASTAnalyzer()
        logger.info("FeatureExtractor initialized")
    
    def extract(self, code: str, language: str) -> Dict[str, Any]:
        """
        Extract all features from code.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Dict: Extracted features
        """
        # Basic features
        basic = self._extract_basic_features(code)
        
        # AST features
        ast_features = self._extract_ast_features(code, language)
        
        # Pattern features
        pattern_features = self._extract_pattern_features(code, language)
        
        # Combine all features
        features = {
            **basic,
            **ast_features,
            **pattern_features
        }
        
        return features
    
    def _extract_basic_features(self, code: str) -> Dict[str, Any]:
        """Extract basic code features."""
        lines = code.split("\n")
        
        return {
            "line_count": len(lines),
            "char_count": len(code),
            "avg_line_length": len(code) / len(lines) if lines else 0,
            "blank_lines": sum(1 for line in lines if not line.strip()),
            "comment_lines": sum(1 for line in lines if line.strip().startswith(("//", "#", "/*"))),
        }
    
    def _extract_ast_features(self, code: str, language: str) -> Dict[str, Any]:
        """Extract AST-based features."""
        root = self.parser.parse(code, language)
        
        if root is None:
            return {
                "ast_node_count": 0,
                "ast_depth": 0,
                "function_count": 0,
                "call_count": 0
            }
        
        return {
            "ast_node_count": self._count_nodes(root),
            "ast_depth": self._calculate_depth(root),
            "function_count": len(self.parser.get_function_nodes(root, language)),
            "call_count": len(self.parser.get_call_nodes(root, language))
        }
    
    def _extract_pattern_features(self, code: str, language: str) -> Dict[str, Any]:
        """Extract vulnerability pattern features."""
        features = {}
        
        # Dangerous function patterns
        dangerous_patterns = {
            "has_strcpy": r"\bstrcpy\s*\(",
            "has_system": r"\bsystem\s*\(",
            "has_eval": r"\beval\s*\(",
            "has_exec": r"\bexec\s*\(",
            "has_malloc": r"\bmalloc\s*\(",
            "has_pointer": r"\*\w+",
            "has_sql_concat": r"(SELECT|INSERT|UPDATE).*\+",
        }
        
        for feature_name, pattern in dangerous_patterns.items():
            features[feature_name] = bool(re.search(pattern, code, re.IGNORECASE))
        
        return features
    
    def _count_nodes(self, node) -> int:
        """Count total nodes in AST."""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count
    
    def _calculate_depth(self, node, current_depth: int = 0) -> int:
        """Calculate maximum depth of AST."""
        if not node.children:
            return current_depth
        
        max_depth = current_depth
        for child in node.children:
            depth = self._calculate_depth(child, current_depth + 1)
            max_depth = max(max_depth, depth)
        
        return max_depth
    
    def extract_for_training(
        self,
        code: str,
        language: str
    ) -> Dict[str, float]:
        """
        Extract numerical features for ML training.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Dict: Numerical features
        """
        features = self.extract(code, language)
        
        # Convert to numerical features
        numerical = {}
        for key, value in features.items():
            if isinstance(value, bool):
                numerical[key] = float(value)
            elif isinstance(value, (int, float)):
                numerical[key] = float(value)
        
        return numerical
