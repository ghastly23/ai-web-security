"""
Fix Validator

Validates generated fixes for syntax and quality.
"""

import ast
import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Fix validation result"""
    is_valid: bool
    syntax_valid: bool
    quality_score: float
    issues: List[str]
    warnings: List[str]
    suggestions: List[str]


class FixValidator:
    """Validates generated code fixes"""
    
    def __init__(self):
        self.validators = {
            "python": self._validate_python,
            "c": self._validate_c,
            "cpp": self._validate_cpp,
            "java": self._validate_java,
            "javascript": self._validate_javascript,
        }
    
    def validate(self, code: str, language: str) -> ValidationResult:
        """
        Validate fixed code
        
        Args:
            code: Fixed code to validate
            language: Programming language
        
        Returns:
            Validation result
        """
        validator = self.validators.get(language, self._validate_generic)
        return validator(code)
    
    def _validate_python(self, code: str) -> ValidationResult:
        """Validate Python code"""
        issues = []
        warnings = []
        suggestions = []
        syntax_valid = True
        
        # Check syntax
        try:
            ast.parse(code)
        except SyntaxError as e:
            syntax_valid = False
            issues.append(f"Syntax error: {str(e)}")
        
        # Check for common issues
        if "eval(" in code or "exec(" in code:
            warnings.append("Use of eval/exec detected - potential security risk")
        
        if "import os" in code and "os.system" in code:
            warnings.append("os.system usage detected - consider subprocess instead")
        
        # Check for best practices
        if re.search(r"except\s*:", code):
            suggestions.append("Use specific exception types instead of bare except")
        
        if "TODO" in code or "FIXME" in code:
            suggestions.append("Code contains TODO/FIXME comments")
        
        # Calculate quality score
        quality_score = self._calculate_quality_score(
            syntax_valid, len(issues), len(warnings), len(suggestions)
        )
        
        return ValidationResult(
            is_valid=syntax_valid and len(issues) == 0,
            syntax_valid=syntax_valid,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def _validate_c(self, code: str) -> ValidationResult:
        """Validate C code"""
        issues = []
        warnings = []
        suggestions = []
        syntax_valid = True
        
        # Basic syntax checks
        if code.count('{') != code.count('}'):
            syntax_valid = False
            issues.append("Mismatched braces")
        
        if code.count('(') != code.count(')'):
            syntax_valid = False
            issues.append("Mismatched parentheses")
        
        # Check for unsafe functions
        unsafe_functions = ['strcpy', 'strcat', 'sprintf', 'gets', 'scanf']
        for func in unsafe_functions:
            if f"{func}(" in code:
                warnings.append(f"Unsafe function {func} detected")
        
        # Check for memory management
        if "malloc(" in code and "free(" not in code:
            warnings.append("malloc without corresponding free - potential memory leak")
        
        # Check for null checks
        if "->" in code:
            if "== NULL" not in code and "!= NULL" not in code:
                suggestions.append("Consider adding NULL pointer checks")
        
        quality_score = self._calculate_quality_score(
            syntax_valid, len(issues), len(warnings), len(suggestions)
        )
        
        return ValidationResult(
            is_valid=syntax_valid and len(issues) == 0,
            syntax_valid=syntax_valid,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def _validate_cpp(self, code: str) -> ValidationResult:
        """Validate C++ code"""
        issues = []
        warnings = []
        suggestions = []
        syntax_valid = True
        
        # Basic syntax checks
        if code.count('{') != code.count('}'):
            syntax_valid = False
            issues.append("Mismatched braces")
        
        # Check for raw pointers
        if "new " in code and "delete " not in code:
            warnings.append("new without delete - consider using smart pointers")
        
        if "new " in code and "unique_ptr" not in code and "shared_ptr" not in code:
            suggestions.append("Consider using smart pointers (unique_ptr/shared_ptr)")
        
        # Check for modern C++ features
        if "NULL" in code:
            suggestions.append("Use nullptr instead of NULL in C++11+")
        
        quality_score = self._calculate_quality_score(
            syntax_valid, len(issues), len(warnings), len(suggestions)
        )
        
        return ValidationResult(
            is_valid=syntax_valid and len(issues) == 0,
            syntax_valid=syntax_valid,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def _validate_java(self, code: str) -> ValidationResult:
        """Validate Java code"""
        issues = []
        warnings = []
        suggestions = []
        syntax_valid = True
        
        # Basic syntax checks
        if code.count('{') != code.count('}'):
            syntax_valid = False
            issues.append("Mismatched braces")
        
        # Check for SQL injection
        if "Statement" in code and "PreparedStatement" not in code:
            warnings.append("Use PreparedStatement instead of Statement for SQL queries")
        
        # Check for exception handling
        if "catch (Exception" in code:
            suggestions.append("Catch specific exceptions instead of generic Exception")
        
        quality_score = self._calculate_quality_score(
            syntax_valid, len(issues), len(warnings), len(suggestions)
        )
        
        return ValidationResult(
            is_valid=syntax_valid and len(issues) == 0,
            syntax_valid=syntax_valid,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def _validate_javascript(self, code: str) -> ValidationResult:
        """Validate JavaScript code"""
        issues = []
        warnings = []
        suggestions = []
        syntax_valid = True
        
        # Basic syntax checks
        if code.count('{') != code.count('}'):
            syntax_valid = False
            issues.append("Mismatched braces")
        
        # Check for XSS vulnerabilities
        if "innerHTML" in code:
            warnings.append("innerHTML usage detected - potential XSS risk")
        
        if "eval(" in code:
            warnings.append("eval() usage detected - security risk")
        
        # Check for modern JavaScript
        if "var " in code:
            suggestions.append("Use let/const instead of var")
        
        quality_score = self._calculate_quality_score(
            syntax_valid, len(issues), len(warnings), len(suggestions)
        )
        
        return ValidationResult(
            is_valid=syntax_valid and len(issues) == 0,
            syntax_valid=syntax_valid,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def _validate_generic(self, code: str) -> ValidationResult:
        """Generic validation for unsupported languages"""
        issues = []
        warnings = []
        suggestions = []
        
        # Basic checks
        if not code.strip():
            issues.append("Empty code")
        
        if code.count('{') != code.count('}'):
            warnings.append("Possibly mismatched braces")
        
        if code.count('(') != code.count(')'):
            warnings.append("Possibly mismatched parentheses")
        
        quality_score = self._calculate_quality_score(
            True, len(issues), len(warnings), len(suggestions)
        )
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            syntax_valid=True,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def _calculate_quality_score(
        self,
        syntax_valid: bool,
        num_issues: int,
        num_warnings: int,
        num_suggestions: int
    ) -> float:
        """Calculate quality score (0-1)"""
        if not syntax_valid:
            return 0.0
        
        score = 1.0
        score -= num_issues * 0.3
        score -= num_warnings * 0.1
        score -= num_suggestions * 0.05
        
        return max(0.0, min(1.0, score))
    
    def validate_fix_safety(self, original: str, fixed: str, language: str) -> Dict[str, Any]:
        """
        Validate that fix doesn't introduce new issues
        
        Args:
            original: Original vulnerable code
            fixed: Fixed code
            language: Programming language
        
        Returns:
            Safety validation result
        """
        original_validation = self.validate(original, language)
        fixed_validation = self.validate(fixed, language)
        
        # Check if fix improved the code
        improved = fixed_validation.quality_score > original_validation.quality_score
        
        # Check if fix introduced new issues
        new_issues = [
            issue for issue in fixed_validation.issues
            if issue not in original_validation.issues
        ]
        
        return {
            "is_safe": len(new_issues) == 0 and fixed_validation.syntax_valid,
            "improved": improved,
            "original_score": original_validation.quality_score,
            "fixed_score": fixed_validation.quality_score,
            "score_improvement": fixed_validation.quality_score - original_validation.quality_score,
            "new_issues": new_issues,
            "fixed_issues": [
                issue for issue in original_validation.issues
                if issue not in fixed_validation.issues
            ]
        }
