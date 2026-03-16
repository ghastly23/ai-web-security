"""
CWE (Common Weakness Enumeration) mapper and database.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass

from app.core.logging import logger


@dataclass
class CWEInfo:
    """CWE information structure."""
    
    cwe_id: str
    name: str
    description: str
    severity: str
    likelihood: str
    impact: str
    detection_methods: List[str]
    common_consequences: List[str]
    affected_resources: List[str]
    references: List[str]


class CWEMapper:
    """Mapper for CWE vulnerability information."""
    
    # Comprehensive CWE database
    CWE_DATABASE = {
        "CWE-78": CWEInfo(
            cwe_id="CWE-78",
            name="OS Command Injection",
            description=(
                "The software constructs all or part of an OS command using "
                "externally-influenced input from an upstream component, but it does "
                "not neutralize or incorrectly neutralizes special elements that could "
                "modify the intended OS command when it is sent to a downstream component."
            ),
            severity="critical",
            likelihood="high",
            impact="complete system compromise",
            detection_methods=[
                "Static analysis",
                "Dynamic testing",
                "Fuzzing",
                "Manual code review"
            ],
            common_consequences=[
                "Arbitrary code execution",
                "Data theft",
                "System compromise",
                "Privilege escalation"
            ],
            affected_resources=[
                "System",
                "Files",
                "Processes",
                "Network"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/78.html",
                "OWASP A03:2021 - Injection"
            ]
        ),
        "CWE-89": CWEInfo(
            cwe_id="CWE-89",
            name="SQL Injection",
            description=(
                "The software constructs all or part of an SQL command using "
                "externally-influenced input from an upstream component, but it does "
                "not neutralize or incorrectly neutralizes special elements that could "
                "modify the intended SQL command when it is sent to a downstream component."
            ),
            severity="critical",
            likelihood="high",
            impact="database compromise",
            detection_methods=[
                "Static analysis",
                "Dynamic testing",
                "Penetration testing",
                "SQL injection scanners"
            ],
            common_consequences=[
                "Data breach",
                "Data manipulation",
                "Authentication bypass",
                "Privilege escalation"
            ],
            affected_resources=[
                "Database",
                "Confidential data",
                "User accounts"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/89.html",
                "OWASP A03:2021 - Injection"
            ]
        ),
        "CWE-120": CWEInfo(
            cwe_id="CWE-120",
            name="Buffer Overflow",
            description=(
                "The program copies an input buffer to an output buffer without "
                "verifying that the size of the input buffer is less than the size "
                "of the output buffer, leading to a buffer overflow."
            ),
            severity="high",
            likelihood="medium",
            impact="code execution or crash",
            detection_methods=[
                "Static analysis",
                "Fuzzing",
                "Memory safety tools",
                "Code review"
            ],
            common_consequences=[
                "Code execution",
                "Denial of service",
                "Memory corruption",
                "System crash"
            ],
            affected_resources=[
                "Memory",
                "System stability",
                "Process execution"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/120.html",
                "OWASP A06:2021 - Vulnerable Components"
            ]
        ),
        "CWE-79": CWEInfo(
            cwe_id="CWE-79",
            name="Cross-Site Scripting (XSS)",
            description=(
                "The software does not neutralize or incorrectly neutralizes "
                "user-controllable input before it is placed in output that is used "
                "as a web page that is served to other users."
            ),
            severity="medium",
            likelihood="high",
            impact="session hijacking or defacement",
            detection_methods=[
                "Static analysis",
                "Dynamic testing",
                "XSS scanners",
                "Manual testing"
            ],
            common_consequences=[
                "Session hijacking",
                "Cookie theft",
                "Phishing",
                "Website defacement"
            ],
            affected_resources=[
                "User sessions",
                "Cookies",
                "Client-side data"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/79.html",
                "OWASP A03:2021 - Injection"
            ]
        ),
        "CWE-22": CWEInfo(
            cwe_id="CWE-22",
            name="Path Traversal",
            description=(
                "The software uses external input to construct a pathname that is "
                "intended to identify a file or directory that is located underneath "
                "a restricted parent directory, but the software does not properly "
                "neutralize special elements within the pathname."
            ),
            severity="high",
            likelihood="medium",
            impact="unauthorized file access",
            detection_methods=[
                "Static analysis",
                "Path traversal testing",
                "Fuzzing",
                "Code review"
            ],
            common_consequences=[
                "Unauthorized file access",
                "Information disclosure",
                "Code execution",
                "System compromise"
            ],
            affected_resources=[
                "File system",
                "Confidential files",
                "Configuration files"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/22.html",
                "OWASP A01:2021 - Broken Access Control"
            ]
        ),
        "CWE-401": CWEInfo(
            cwe_id="CWE-401",
            name="Memory Leak",
            description=(
                "The software does not sufficiently track and release allocated memory "
                "after it has been used, which slowly consumes remaining memory."
            ),
            severity="medium",
            likelihood="medium",
            impact="resource exhaustion",
            detection_methods=[
                "Memory profiling",
                "Static analysis",
                "Valgrind",
                "Runtime monitoring"
            ],
            common_consequences=[
                "Resource exhaustion",
                "Denial of service",
                "Performance degradation",
                "System instability"
            ],
            affected_resources=[
                "Memory",
                "System performance",
                "Availability"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/401.html",
                "OWASP A04:2021 - Insecure Design"
            ]
        ),
        "CWE-476": CWEInfo(
            cwe_id="CWE-476",
            name="NULL Pointer Dereference",
            description=(
                "A NULL pointer dereference occurs when the application dereferences "
                "a pointer that it expects to be valid, but is NULL, typically causing "
                "a crash or exit."
            ),
            severity="medium",
            likelihood="medium",
            impact="denial of service",
            detection_methods=[
                "Static analysis",
                "Null pointer checkers",
                "Runtime testing",
                "Code review"
            ],
            common_consequences=[
                "Application crash",
                "Denial of service",
                "Unexpected behavior",
                "Data corruption"
            ],
            affected_resources=[
                "Application availability",
                "System stability",
                "Data integrity"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/476.html",
                "OWASP A04:2021 - Insecure Design"
            ]
        ),
        "CWE-798": CWEInfo(
            cwe_id="CWE-798",
            name="Hardcoded Credentials",
            description=(
                "The software contains hard-coded credentials, such as a password or "
                "cryptographic key, which it uses for its own inbound authentication, "
                "outbound communication to external components, or encryption of internal data."
            ),
            severity="high",
            likelihood="high",
            impact="authentication bypass",
            detection_methods=[
                "Static analysis",
                "Secret scanning",
                "Code review",
                "Credential detection tools"
            ],
            common_consequences=[
                "Authentication bypass",
                "Unauthorized access",
                "Data breach",
                "System compromise"
            ],
            affected_resources=[
                "Authentication system",
                "User accounts",
                "Confidential data"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/798.html",
                "OWASP A07:2021 - Identification and Authentication Failures"
            ]
        ),
        "CWE-502": CWEInfo(
            cwe_id="CWE-502",
            name="Deserialization of Untrusted Data",
            description=(
                "The application deserializes untrusted data without sufficiently "
                "verifying that the resulting data will be valid."
            ),
            severity="critical",
            likelihood="medium",
            impact="remote code execution",
            detection_methods=[
                "Static analysis",
                "Dynamic testing",
                "Deserialization scanners",
                "Code review"
            ],
            common_consequences=[
                "Remote code execution",
                "Denial of service",
                "Data tampering",
                "Authentication bypass"
            ],
            affected_resources=[
                "Application logic",
                "System integrity",
                "Data integrity"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/502.html",
                "OWASP A08:2021 - Software and Data Integrity Failures"
            ]
        ),
        "CWE-362": CWEInfo(
            cwe_id="CWE-362",
            name="Race Condition",
            description=(
                "The program contains a code sequence that can run concurrently with "
                "other code, and the code sequence requires temporary, exclusive access "
                "to a shared resource, but a timing window exists in which the shared "
                "resource can be modified by another code sequence."
            ),
            severity="medium",
            likelihood="low",
            impact="data corruption or privilege escalation",
            detection_methods=[
                "Concurrency testing",
                "Static analysis",
                "Thread analysis",
                "Code review"
            ],
            common_consequences=[
                "Data corruption",
                "Privilege escalation",
                "Denial of service",
                "Unexpected behavior"
            ],
            affected_resources=[
                "Shared resources",
                "Data integrity",
                "System state"
            ],
            references=[
                "https://cwe.mitre.org/data/definitions/362.html",
                "OWASP A04:2021 - Insecure Design"
            ]
        )
    }
    
    def __init__(self):
        """Initialize CWE mapper."""
        logger.info(f"CWEMapper initialized with {len(self.CWE_DATABASE)} CWEs")
    
    def get_cwe_info(self, cwe_id: str) -> Optional[CWEInfo]:
        """
        Get CWE information by ID.
        
        Args:
            cwe_id: CWE identifier (e.g., "CWE-78")
            
        Returns:
            CWEInfo or None
        """
        return self.CWE_DATABASE.get(cwe_id)
    
    def get_all_cwes(self) -> List[str]:
        """Get list of all supported CWE IDs."""
        return list(self.CWE_DATABASE.keys())
    
    def search_by_name(self, name: str) -> List[CWEInfo]:
        """
        Search CWEs by name.
        
        Args:
            name: Search term
            
        Returns:
            List of matching CWEInfo
        """
        results = []
        name_lower = name.lower()
        
        for cwe_info in self.CWE_DATABASE.values():
            if name_lower in cwe_info.name.lower():
                results.append(cwe_info)
        
        return results
    
    def get_by_severity(self, severity: str) -> List[CWEInfo]:
        """
        Get CWEs by severity level.
        
        Args:
            severity: Severity level (critical, high, medium, low)
            
        Returns:
            List of CWEInfo
        """
        return [
            cwe for cwe in self.CWE_DATABASE.values()
            if cwe.severity == severity.lower()
        ]
