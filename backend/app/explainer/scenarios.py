"""
Attack scenario generator for vulnerabilities.
"""

from typing import Dict, Any, List, Optional

from app.core.logging import logger


class ScenarioGenerator:
    """Generate attack scenarios for vulnerabilities."""
    
    # Attack scenario templates
    SCENARIOS = {
        "buffer_overflow": {
            "title": "Buffer Overflow Attack",
            "steps": [
                "Attacker identifies input field that copies data to fixed-size buffer",
                "Attacker crafts input larger than buffer size",
                "Input overflows buffer and overwrites adjacent memory",
                "Attacker overwrites return address or function pointers",
                "Malicious code executes with application privileges"
            ],
            "prerequisites": [
                "Application accepts user input",
                "Input is copied to fixed-size buffer without bounds checking",
                "Memory layout is predictable or can be discovered"
            ],
            "impact": [
                "Arbitrary code execution",
                "Complete system compromise",
                "Data theft or manipulation",
                "Denial of service"
            ],
            "real_world_example": (
                "The Morris Worm (1988) exploited a buffer overflow in the Unix "
                "fingerd daemon, affecting thousands of systems."
            )
        },
        "command_injection": {
            "title": "OS Command Injection Attack",
            "steps": [
                "Attacker identifies input that is used in system command",
                "Attacker injects shell metacharacters (;, |, &, etc.)",
                "Application executes attacker's commands alongside intended command",
                "Attacker gains shell access or executes arbitrary commands",
                "Attacker escalates privileges or installs backdoor"
            ],
            "prerequisites": [
                "Application executes system commands",
                "User input is incorporated into commands",
                "Input is not properly sanitized"
            ],
            "impact": [
                "Complete system compromise",
                "Data exfiltration",
                "Malware installation",
                "Lateral movement in network"
            ],
            "real_world_example": (
                "Shellshock (2014) allowed attackers to execute arbitrary commands "
                "through specially crafted environment variables in Bash."
            )
        },
        "sql_injection": {
            "title": "SQL Injection Attack",
            "steps": [
                "Attacker identifies input field used in SQL query",
                "Attacker injects SQL syntax (', --, UNION, etc.)",
                "Application executes modified SQL query",
                "Attacker extracts, modifies, or deletes database data",
                "Attacker may gain admin access or execute OS commands"
            ],
            "prerequisites": [
                "Application uses dynamic SQL queries",
                "User input is concatenated into queries",
                "Input is not parameterized or sanitized"
            ],
            "impact": [
                "Complete database compromise",
                "Data breach",
                "Authentication bypass",
                "Data manipulation or deletion"
            ],
            "real_world_example": (
                "The 2008 Heartland Payment Systems breach exposed 130 million "
                "credit card numbers through SQL injection."
            )
        },
        "xss": {
            "title": "Cross-Site Scripting (XSS) Attack",
            "steps": [
                "Attacker identifies input reflected in web page",
                "Attacker injects malicious JavaScript code",
                "Victim visits page with injected script",
                "Script executes in victim's browser",
                "Attacker steals cookies, session tokens, or performs actions as victim"
            ],
            "prerequisites": [
                "Application reflects user input in HTML",
                "Input is not properly encoded or sanitized",
                "Content Security Policy is not implemented"
            ],
            "impact": [
                "Session hijacking",
                "Cookie theft",
                "Phishing attacks",
                "Website defacement"
            ],
            "real_world_example": (
                "The 2005 Samy worm on MySpace used XSS to propagate, affecting "
                "over 1 million users in 20 hours."
            )
        },
        "path_traversal": {
            "title": "Path Traversal Attack",
            "steps": [
                "Attacker identifies file access functionality",
                "Attacker uses ../ sequences to navigate directory structure",
                "Application accesses files outside intended directory",
                "Attacker reads sensitive files (passwords, config, source code)",
                "Attacker may write files or execute code"
            ],
            "prerequisites": [
                "Application accepts file paths from user input",
                "Path validation is insufficient",
                "File system permissions allow access"
            ],
            "impact": [
                "Unauthorized file access",
                "Source code disclosure",
                "Configuration file exposure",
                "Potential code execution"
            ],
            "real_world_example": (
                "The 2019 Citrix ADC vulnerability (CVE-2019-19781) allowed "
                "path traversal leading to remote code execution."
            )
        },
        "hardcoded_secret": {
            "title": "Hardcoded Credentials Exploitation",
            "steps": [
                "Attacker obtains application binary or source code",
                "Attacker extracts hardcoded credentials using strings or decompilation",
                "Attacker uses credentials to authenticate",
                "Attacker gains unauthorized access to systems or data",
                "Attacker may pivot to other systems using same credentials"
            ],
            "prerequisites": [
                "Credentials are embedded in code",
                "Attacker can access binary or source code",
                "Credentials are still valid"
            ],
            "impact": [
                "Authentication bypass",
                "Unauthorized system access",
                "Data breach",
                "Lateral movement"
            ],
            "real_world_example": (
                "The 2019 Verkada breach exposed hardcoded credentials in their "
                "security camera system, affecting 150,000 cameras."
            )
        }
    }
    
    def __init__(self):
        """Initialize scenario generator."""
        logger.info("ScenarioGenerator initialized")
    
    def generate(
        self,
        vulnerability_type: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate attack scenario.
        
        Args:
            vulnerability_type: Type of vulnerability
            context: Additional context
            
        Returns:
            Dict: Attack scenario
        """
        scenario = self.SCENARIOS.get(vulnerability_type)
        
        if not scenario:
            return self._generate_generic_scenario(vulnerability_type)
        
        # Customize scenario based on context
        customized = scenario.copy()
        
        if context:
            customized = self._customize_scenario(customized, context)
        
        return customized
    
    def _generate_generic_scenario(self, vulnerability_type: str) -> Dict[str, Any]:
        """Generate generic scenario for unknown vulnerability types."""
        return {
            "title": f"{vulnerability_type.replace('_', ' ').title()} Attack",
            "steps": [
                "Attacker identifies vulnerable component",
                "Attacker crafts exploit payload",
                "Exploit is delivered to target",
                "Vulnerability is triggered",
                "Attacker achieves objective"
            ],
            "prerequisites": [
                "Vulnerable component is accessible",
                "Attacker has necessary knowledge or tools"
            ],
            "impact": [
                "Security compromise",
                "Potential data loss",
                "System instability"
            ],
            "real_world_example": "Various real-world incidents have exploited similar vulnerabilities."
        }
    
    def _customize_scenario(
        self,
        scenario: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Customize scenario based on context."""
        customized = scenario.copy()
        
        # Add context-specific information
        if context.get("file_path"):
            customized["affected_file"] = context["file_path"]
        
        if context.get("line_number"):
            customized["affected_line"] = context["line_number"]
        
        if context.get("function_name"):
            customized["affected_function"] = context["function_name"]
        
        return customized
    
    def get_mitigation_timeline(
        self,
        severity: str
    ) -> Dict[str, str]:
        """
        Get recommended mitigation timeline.
        
        Args:
            severity: Severity level
            
        Returns:
            Dict: Timeline recommendations
        """
        timelines = {
            "critical": {
                "immediate": "Stop deployment, fix immediately",
                "short_term": "Deploy fix within 24 hours",
                "long_term": "Implement additional security controls"
            },
            "high": {
                "immediate": "Prioritize fix in current sprint",
                "short_term": "Deploy fix within 1 week",
                "long_term": "Review similar code patterns"
            },
            "medium": {
                "immediate": "Add to backlog with high priority",
                "short_term": "Fix within 1 month",
                "long_term": "Implement preventive measures"
            },
            "low": {
                "immediate": "Document and track",
                "short_term": "Fix in next release cycle",
                "long_term": "Consider during refactoring"
            }
        }
        
        return timelines.get(severity.lower(), timelines["medium"])
