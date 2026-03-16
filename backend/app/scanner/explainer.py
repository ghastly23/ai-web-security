"""
Vulnerability explanation generator.
"""

from typing import Optional, Dict
import re

from app.core.logging import logger
from app.dataset.models import VulnerabilityType


class VulnerabilityExplainer:
    """Generator for vulnerability explanations."""
    
    # Vulnerability patterns and explanations
    VULNERABILITY_PATTERNS = {
        VulnerabilityType.BUFFER_OVERFLOW: {
            "patterns": [
                r"strcpy\s*\(",
                r"strcat\s*\(",
                r"sprintf\s*\(",
                r"gets\s*\(",
            ],
            "explanation": (
                "Buffer overflow vulnerability detected. The code uses unsafe string "
                "functions that don't perform bounds checking, which can lead to "
                "buffer overflows and potential code execution."
            ),
            "severity": "high",
            "cwe": "CWE-120"
        },
        VulnerabilityType.COMMAND_INJECTION: {
            "patterns": [
                r"system\s*\(",
                r"exec\s*\(",
                r"popen\s*\(",
                r"eval\s*\(",
            ],
            "explanation": (
                "Command injection vulnerability detected. The code executes system "
                "commands or evaluates code that may include user input, allowing "
                "attackers to execute arbitrary commands."
            ),
            "severity": "critical",
            "cwe": "CWE-78"
        },
        VulnerabilityType.SQL_INJECTION: {
            "patterns": [
                r"execute\s*\(\s*[\"'].*%s",
                r"query\s*\(\s*[\"'].*\+",
                r"SELECT.*\+.*FROM",
            ],
            "explanation": (
                "SQL injection vulnerability detected. The code constructs SQL queries "
                "using string concatenation or formatting with user input, allowing "
                "attackers to manipulate database queries."
            ),
            "severity": "critical",
            "cwe": "CWE-89"
        },
        VulnerabilityType.PATH_TRAVERSAL: {
            "patterns": [
                r"open\s*\(.*\+",
                r"fopen\s*\(.*\+",
                r"\.\./",
            ],
            "explanation": (
                "Path traversal vulnerability detected. The code uses file paths that "
                "may include user input without proper validation, allowing attackers "
                "to access files outside the intended directory."
            ),
            "severity": "high",
            "cwe": "CWE-22"
        },
        VulnerabilityType.XSS: {
            "patterns": [
                r"innerHTML\s*=",
                r"document\.write\s*\(",
                r"eval\s*\(",
            ],
            "explanation": (
                "Cross-Site Scripting (XSS) vulnerability detected. The code inserts "
                "user input into HTML without proper sanitization, allowing attackers "
                "to inject malicious scripts."
            ),
            "severity": "medium",
            "cwe": "CWE-79"
        },
        VulnerabilityType.MEMORY_LEAK: {
            "patterns": [
                r"malloc\s*\(",
                r"new\s+\w+",
            ],
            "explanation": (
                "Potential memory leak detected. The code allocates memory but may not "
                "properly free it in all code paths, leading to memory exhaustion."
            ),
            "severity": "medium",
            "cwe": "CWE-401"
        },
        VulnerabilityType.NULL_POINTER: {
            "patterns": [
                r"\*\s*\w+\s*(?!.*!=\s*NULL)",
                r"->\s*\w+\s*(?!.*!=\s*NULL)",
            ],
            "explanation": (
                "Null pointer dereference vulnerability detected. The code dereferences "
                "a pointer without checking if it's NULL, which can cause crashes."
            ),
            "severity": "medium",
            "cwe": "CWE-476"
        },
        VulnerabilityType.HARDCODED_SECRET: {
            "patterns": [
                r"password\s*=\s*[\"'][^\"']+[\"']",
                r"api_key\s*=\s*[\"'][^\"']+[\"']",
                r"secret\s*=\s*[\"'][^\"']+[\"']",
            ],
            "explanation": (
                "Hardcoded secret detected. The code contains hardcoded credentials "
                "or API keys, which can be extracted by attackers."
            ),
            "severity": "high",
            "cwe": "CWE-798"
        }
    }
    
    def __init__(self):
        """Initialize explainer."""
        logger.info("VulnerabilityExplainer initialized")
    
    def explain(
        self,
        code: str,
        is_vulnerable: bool,
        confidence: float
    ) -> Dict[str, Optional[str]]:
        """
        Generate explanation for vulnerability prediction.
        
        Args:
            code: Source code
            is_vulnerable: Whether code is vulnerable
            confidence: Prediction confidence
            
        Returns:
            Dict containing explanation, severity, and CWE
        """
        if not is_vulnerable:
            return {
                "explanation": "No vulnerabilities detected. The code appears to follow secure coding practices.",
                "severity": None,
                "cwe": None,
                "vulnerability_type": None
            }
        
        # Detect vulnerability type from patterns
        vuln_type = self._detect_vulnerability_type(code)
        
        if vuln_type and vuln_type in self.VULNERABILITY_PATTERNS:
            vuln_info = self.VULNERABILITY_PATTERNS[vuln_type]
            explanation = vuln_info["explanation"]
            
            if confidence < 0.7:
                explanation += f" (Confidence: {confidence:.2%} - may require manual review)"
            
            return {
                "explanation": explanation,
                "severity": vuln_info["severity"],
                "cwe": vuln_info["cwe"],
                "vulnerability_type": vuln_type.value
            }
        
        # Generic explanation
        return {
            "explanation": (
                f"Potential security vulnerability detected with {confidence:.2%} confidence. "
                "Manual code review recommended to identify specific issues."
            ),
            "severity": "medium",
            "cwe": None,
            "vulnerability_type": "other"
        }
    
    def _detect_vulnerability_type(self, code: str) -> Optional[VulnerabilityType]:
        """
        Detect vulnerability type from code patterns.
        
        Args:
            code: Source code
            
        Returns:
            VulnerabilityType or None
        """
        for vuln_type, info in self.VULNERABILITY_PATTERNS.items():
            for pattern in info["patterns"]:
                if re.search(pattern, code, re.IGNORECASE):
                    return vuln_type
        
        return None
    
    def suggest_fix(
        self,
        code: str,
        vulnerability_type: Optional[str]
    ) -> Optional[str]:
        """
        Suggest fix for detected vulnerability.
        
        Args:
            code: Source code
            vulnerability_type: Type of vulnerability
            
        Returns:
            Suggested fix or None
        """
        if not vulnerability_type:
            return None
        
        fixes = {
            "buffer_overflow": (
                "Replace unsafe functions with safe alternatives:\n"
                "- Use strncpy() instead of strcpy()\n"
                "- Use strncat() instead of strcat()\n"
                "- Use snprintf() instead of sprintf()\n"
                "- Always check buffer bounds before copying"
            ),
            "command_injection": (
                "Avoid executing system commands with user input:\n"
                "- Use parameterized APIs instead of system()\n"
                "- Validate and sanitize all user input\n"
                "- Use allowlists for permitted commands\n"
                "- Consider using safer alternatives to shell execution"
            ),
            "sql_injection": (
                "Use parameterized queries:\n"
                "- Use prepared statements with bound parameters\n"
                "- Never concatenate user input into SQL queries\n"
                "- Use ORM frameworks when possible\n"
                "- Validate and sanitize all user input"
            ),
            "path_traversal": (
                "Validate file paths:\n"
                "- Use allowlists for permitted paths\n"
                "- Canonicalize paths and check they're within allowed directories\n"
                "- Reject paths containing '../' or absolute paths\n"
                "- Use path validation libraries"
            ),
            "xss": (
                "Sanitize output:\n"
                "- Use textContent instead of innerHTML\n"
                "- Encode HTML entities in user input\n"
                "- Use Content Security Policy (CSP)\n"
                "- Validate and sanitize all user input"
            ),
            "memory_leak": (
                "Properly manage memory:\n"
                "- Always free allocated memory\n"
                "- Use RAII patterns in C++\n"
                "- Check for memory leaks with tools like Valgrind\n"
                "- Consider using smart pointers"
            ),
            "null_pointer": (
                "Check pointers before dereferencing:\n"
                "- Always check if pointer is NULL before use\n"
                "- Initialize pointers to NULL\n"
                "- Use assertions for debugging\n"
                "- Consider using optional types"
            ),
            "hardcoded_secret": (
                "Use secure credential management:\n"
                "- Store secrets in environment variables\n"
                "- Use secret management services (AWS Secrets Manager, etc.)\n"
                "- Never commit secrets to version control\n"
                "- Rotate credentials regularly"
            )
        }
        
        return fixes.get(vulnerability_type)
