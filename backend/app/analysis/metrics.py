"""
Code complexity and quality metrics.
"""

from typing import Dict, Any
import re

from app.core.logging import logger
from app.analysis.parser import CodeParser


class CodeMetrics:
    """Calculator for code complexity and quality metrics."""
    
    def __init__(self):
        """Initialize metrics calculator."""
        self.parser = CodeParser()
        logger.info("CodeMetrics initialized")
    
    def calculate(self, code: str, language: str) -> Dict[str, Any]:
        """
        Calculate all code metrics.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Dict: Code metrics
        """
        return {
            "cyclomatic_complexity": self.cyclomatic_complexity(code, language),
            "lines_of_code": self.lines_of_code(code),
            "comment_ratio": self.comment_ratio(code, language),
            "function_length": self.average_function_length(code, language),
            "nesting_depth": self.max_nesting_depth(code, language),
            "maintainability_index": self.maintainability_index(code, language)
        }
    
    def cyclomatic_complexity(self, code: str, language: str) -> int:
        """
        Calculate cyclomatic complexity.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            int: Cyclomatic complexity
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return 1
        
        complexity = 1
        
        # Decision points
        decision_types = [
            "if_statement",
            "while_statement",
            "for_statement",
            "case_statement",
            "conditional_expression",
            "catch_clause"
        ]
        
        for decision_type in decision_types:
            nodes = self.parser.find_nodes_by_type(root, decision_type)
            complexity += len(nodes)
        
        # Logical operators
        logical_operators = ["&&", "||", "and", "or"]
        for op in logical_operators:
            complexity += code.count(op)
        
        return complexity
    
    def lines_of_code(self, code: str) -> Dict[str, int]:
        """
        Count lines of code.
        
        Args:
            code: Source code
            
        Returns:
            Dict: Line counts
        """
        lines = code.split("\n")
        
        total = len(lines)
        blank = sum(1 for line in lines if not line.strip())
        code_lines = total - blank
        
        return {
            "total": total,
            "blank": blank,
            "code": code_lines
        }
    
    def comment_ratio(self, code: str, language: str) -> float:
        """
        Calculate comment to code ratio.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            float: Comment ratio (0-1)
        """
        lines = code.split("\n")
        
        comment_patterns = {
            "c": [r"^\s*//", r"^\s*/\*"],
            "cpp": [r"^\s*//", r"^\s*/\*"],
            "python": [r"^\s*#"],
            "javascript": [r"^\s*//", r"^\s*/\*"],
            "java": [r"^\s*//", r"^\s*/\*"],
        }
        
        patterns = comment_patterns.get(language.lower(), [r"^\s*//", r"^\s*#"])
        
        comment_lines = 0
        for line in lines:
            for pattern in patterns:
                if re.match(pattern, line):
                    comment_lines += 1
                    break
        
        total_lines = len([l for l in lines if l.strip()])
        
        return comment_lines / total_lines if total_lines > 0 else 0.0
    
    def average_function_length(self, code: str, language: str) -> float:
        """
        Calculate average function length.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            float: Average function length in lines
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return 0.0
        
        functions = self.parser.get_function_nodes(root, language)
        
        if not functions:
            return 0.0
        
        total_lines = sum(
            func.end_point[0] - func.start_point[0] + 1
            for func in functions
        )
        
        return total_lines / len(functions)
    
    def max_nesting_depth(self, code: str, language: str) -> int:
        """
        Calculate maximum nesting depth.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            int: Maximum nesting depth
        """
        root = self.parser.parse(code, language)
        
        if root is None:
            return 0
        
        return self._calculate_node_depth(root)
    
    def _calculate_node_depth(self, node, current_depth: int = 0) -> int:
        """Calculate maximum depth of node tree."""
        if not node.children:
            return current_depth
        
        max_depth = current_depth
        for child in node.children:
            depth = self._calculate_node_depth(child, current_depth + 1)
            max_depth = max(max_depth, depth)
        
        return max_depth
    
    def maintainability_index(self, code: str, language: str) -> float:
        """
        Calculate maintainability index (0-100).
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            float: Maintainability index
        """
        import math
        
        loc = self.lines_of_code(code)
        complexity = self.cyclomatic_complexity(code, language)
        
        # Simplified maintainability index
        # MI = 171 - 5.2 * ln(V) - 0.23 * G - 16.2 * ln(LOC)
        # Where V = volume, G = complexity, LOC = lines of code
        
        volume = loc["code"] * math.log(max(loc["code"], 1))
        
        mi = 171 - 5.2 * math.log(max(volume, 1)) - 0.23 * complexity - 16.2 * math.log(max(loc["code"], 1))
        
        # Normalize to 0-100
        mi = max(0, min(100, mi))
        
        return round(mi, 2)
    
    def get_quality_rating(self, code: str, language: str) -> str:
        """
        Get overall code quality rating.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            str: Quality rating (A-F)
        """
        mi = self.maintainability_index(code, language)
        
        if mi >= 85:
            return "A"
        elif mi >= 70:
            return "B"
        elif mi >= 50:
            return "C"
        elif mi >= 25:
            return "D"
        else:
            return "F"
