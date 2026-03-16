"""
Fix Generator

Generates code fixes by applying patterns to vulnerable code.
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

from .patterns import FixPatternLibrary, FixPattern


@dataclass
class CodeFix:
    """Generated code fix"""
    fix_id: str
    vulnerability_type: str
    language: str
    original_code: str
    fixed_code: str
    description: str
    explanation: str
    confidence: float
    line_start: int
    line_end: int
    diff: str
    pattern_used: str


class FixGenerator:
    """Generates code fixes for vulnerabilities"""
    
    def __init__(self):
        self.pattern_library = FixPatternLibrary()
    
    def generate_fixes(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        line_number: int = None,
        context: Dict[str, Any] = None
    ) -> List[CodeFix]:
        """
        Generate fixes for vulnerable code
        
        Args:
            code: Vulnerable code snippet
            vulnerability_type: Type of vulnerability
            language: Programming language
            line_number: Line number of vulnerability
            context: Additional context
        
        Returns:
            List of possible fixes
        """
        fixes = []
        
        # Get applicable patterns
        patterns = self.pattern_library.get_patterns(vulnerability_type, language)
        
        if not patterns:
            # Generate generic fix if no patterns match
            generic_fix = self._generate_generic_fix(
                code, vulnerability_type, language, line_number
            )
            if generic_fix:
                fixes.append(generic_fix)
            return fixes
        
        # Try each pattern
        for idx, pattern in enumerate(patterns):
            fix = self._apply_pattern(
                code, pattern, line_number, idx
            )
            if fix:
                fixes.append(fix)
        
        return fixes
    
    def _apply_pattern(
        self,
        code: str,
        pattern: FixPattern,
        line_number: int,
        fix_index: int
    ) -> Optional[CodeFix]:
        """Apply a fix pattern to code"""
        try:
            # Try to match vulnerable pattern
            match = re.search(pattern.vulnerable_pattern, code, re.MULTILINE)
            
            if not match:
                return None
            
            # Extract matched groups
            groups = match.groups()
            
            # Generate fixed code
            if groups:
                # Format fix pattern with captured groups
                try:
                    fixed_pattern = pattern.fixed_pattern.format(*groups)
                except:
                    fixed_pattern = pattern.fixed_pattern
            else:
                fixed_pattern = pattern.fixed_pattern
            
            # Replace vulnerable code
            fixed_code = code[:match.start()] + fixed_pattern + code[match.end():]
            
            # Calculate line numbers
            lines_before = code[:match.start()].count('\n')
            lines_in_match = code[match.start():match.end()].count('\n')
            
            line_start = (line_number or 1) + lines_before
            line_end = line_start + lines_in_match
            
            # Generate diff
            diff = self._generate_diff(code, fixed_code, line_start)
            
            return CodeFix(
                fix_id=f"fix_{pattern.vulnerability_type}_{fix_index}",
                vulnerability_type=pattern.vulnerability_type,
                language=pattern.language,
                original_code=code,
                fixed_code=fixed_code,
                description=pattern.description,
                explanation=pattern.explanation,
                confidence=pattern.confidence,
                line_start=line_start,
                line_end=line_end,
                diff=diff,
                pattern_used=pattern.pattern_name
            )
        
        except Exception as e:
            return None
    
    def _generate_generic_fix(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        line_number: int
    ) -> Optional[CodeFix]:
        """Generate a generic fix suggestion"""
        generic_fixes = {
            "buffer_overflow": {
                "description": "Add bounds checking",
                "suggestion": "// Add input validation and use safe functions\n// Check buffer sizes before copying\n// Use strncpy, snprintf instead of strcpy, sprintf",
                "explanation": "Validate input sizes and use bounded string functions"
            },
            "command_injection": {
                "description": "Sanitize input and avoid shell execution",
                "suggestion": "// Validate and sanitize all user input\n// Use parameterized execution instead of shell\n// Whitelist allowed commands",
                "explanation": "Never pass unsanitized user input to system commands"
            },
            "sql_injection": {
                "description": "Use parameterized queries",
                "suggestion": "// Use prepared statements with parameter binding\n// Never concatenate user input into SQL queries\n// Use ORM frameworks when possible",
                "explanation": "Always use parameterized queries to prevent SQL injection"
            },
            "xss": {
                "description": "Escape output and validate input",
                "suggestion": "// Escape all user-controlled data before output\n// Use context-appropriate encoding\n// Implement Content Security Policy",
                "explanation": "Encode user input based on output context (HTML, JavaScript, URL)"
            },
            "path_traversal": {
                "description": "Validate and normalize file paths",
                "suggestion": "// Validate paths against whitelist\n// Use canonical paths\n// Restrict access to specific directories",
                "explanation": "Validate all file paths and restrict to allowed directories"
            },
            "memory_leak": {
                "description": "Ensure proper memory cleanup",
                "suggestion": "// Free all allocated memory\n// Use smart pointers in C++\n// Check for memory leaks with tools",
                "explanation": "Always free allocated memory and use RAII patterns"
            },
            "null_pointer": {
                "description": "Add null pointer checks",
                "suggestion": "// Check for NULL before dereferencing\n// Initialize pointers properly\n// Use optional types when available",
                "explanation": "Always validate pointers before use"
            },
            "hardcoded_credentials": {
                "description": "Use secure credential storage",
                "suggestion": "// Store credentials in environment variables\n// Use secure vaults (AWS Secrets Manager, HashiCorp Vault)\n// Never commit credentials to version control",
                "explanation": "Store credentials securely outside of source code"
            }
        }
        
        fix_info = generic_fixes.get(vulnerability_type)
        if not fix_info:
            return None
        
        fixed_code = f"{fix_info['suggestion']}\n{code}"
        diff = self._generate_diff(code, fixed_code, line_number or 1)
        
        return CodeFix(
            fix_id=f"fix_{vulnerability_type}_generic",
            vulnerability_type=vulnerability_type,
            language=language,
            original_code=code,
            fixed_code=fixed_code,
            description=fix_info["description"],
            explanation=fix_info["explanation"],
            confidence=0.70,
            line_start=line_number or 1,
            line_end=(line_number or 1) + code.count('\n'),
            diff=diff,
            pattern_used="generic"
        )
    
    def _generate_diff(self, original: str, fixed: str, line_start: int) -> str:
        """Generate unified diff format"""
        original_lines = original.split('\n')
        fixed_lines = fixed.split('\n')
        
        diff_lines = []
        diff_lines.append(f"@@ -{line_start},{len(original_lines)} +{line_start},{len(fixed_lines)} @@")
        
        # Simple diff (can be enhanced with difflib)
        for line in original_lines:
            diff_lines.append(f"- {line}")
        
        for line in fixed_lines:
            diff_lines.append(f"+ {line}")
        
        return '\n'.join(diff_lines)
    
    def generate_multiple_fixes(
        self,
        code: str,
        vulnerability_type: str,
        language: str,
        max_fixes: int = 3
    ) -> List[CodeFix]:
        """Generate multiple fix options"""
        fixes = self.generate_fixes(code, vulnerability_type, language)
        
        # Sort by confidence and return top N
        fixes.sort(key=lambda x: x.confidence, reverse=True)
        return fixes[:max_fixes]
    
    def get_best_fix(
        self,
        code: str,
        vulnerability_type: str,
        language: str
    ) -> Optional[CodeFix]:
        """Get the best fix option"""
        fixes = self.generate_fixes(code, vulnerability_type, language)
        
        if not fixes:
            return None
        
        # Return highest confidence fix
        return max(fixes, key=lambda x: x.confidence)
