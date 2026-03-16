"""
Fix Pattern Library

Contains fix patterns and templates for common vulnerabilities.
"""

from typing import Dict, List, Any
from dataclasses import dataclass


@dataclass
class FixPattern:
    """Fix pattern for a vulnerability"""
    vulnerability_type: str
    language: str
    pattern_name: str
    description: str
    vulnerable_pattern: str
    fixed_pattern: str
    explanation: str
    confidence: float


class FixPatternLibrary:
    """Library of fix patterns for various vulnerabilities"""
    
    def __init__(self):
        self.patterns = self._initialize_patterns()
    
    def _initialize_patterns(self) -> Dict[str, List[FixPattern]]:
        """Initialize fix patterns for all vulnerability types"""
        patterns = {}
        
        # Buffer Overflow patterns
        patterns["buffer_overflow"] = self._buffer_overflow_patterns()
        
        # Command Injection patterns
        patterns["command_injection"] = self._command_injection_patterns()
        
        # SQL Injection patterns
        patterns["sql_injection"] = self._sql_injection_patterns()
        
        # XSS patterns
        patterns["xss"] = self._xss_patterns()
        
        # Path Traversal patterns
        patterns["path_traversal"] = self._path_traversal_patterns()
        
        # Memory Leak patterns
        patterns["memory_leak"] = self._memory_leak_patterns()
        
        # Null Pointer patterns
        patterns["null_pointer"] = self._null_pointer_patterns()
        
        # Hardcoded Credentials patterns
        patterns["hardcoded_credentials"] = self._hardcoded_credentials_patterns()
        
        return patterns
    
    def _buffer_overflow_patterns(self) -> List[FixPattern]:
        """Buffer overflow fix patterns"""
        return [
            FixPattern(
                vulnerability_type="buffer_overflow",
                language="c",
                pattern_name="strcpy_to_strncpy",
                description="Replace strcpy with strncpy",
                vulnerable_pattern=r"strcpy\s*\(\s*(\w+)\s*,\s*(\w+)\s*\)",
                fixed_pattern="strncpy({0}, {1}, sizeof({0}) - 1); {0}[sizeof({0}) - 1] = '\\0'",
                explanation="Use strncpy with size limit and ensure null termination",
                confidence=0.95
            ),
            FixPattern(
                vulnerability_type="buffer_overflow",
                language="c",
                pattern_name="sprintf_to_snprintf",
                description="Replace sprintf with snprintf",
                vulnerable_pattern=r"sprintf\s*\(\s*(\w+)\s*,",
                fixed_pattern="snprintf({0}, sizeof({0}),",
                explanation="Use snprintf to prevent buffer overflow",
                confidence=0.95
            ),
            FixPattern(
                vulnerability_type="buffer_overflow",
                language="c",
                pattern_name="gets_to_fgets",
                description="Replace gets with fgets",
                vulnerable_pattern=r"gets\s*\(\s*(\w+)\s*\)",
                fixed_pattern="fgets({0}, sizeof({0}), stdin)",
                explanation="Use fgets with size limit instead of unsafe gets",
                confidence=0.98
            ),
        ]
    
    def _command_injection_patterns(self) -> List[FixPattern]:
        """Command injection fix patterns"""
        return [
            FixPattern(
                vulnerability_type="command_injection",
                language="c",
                pattern_name="system_to_execve",
                description="Replace system() with execve()",
                vulnerable_pattern=r"system\s*\(",
                fixed_pattern="// Use execve() with argument array instead of system()\n// char *args[] = {\"command\", \"arg1\", NULL};\n// execve(\"/path/to/command\", args, NULL);",
                explanation="Use execve with argument array to prevent command injection",
                confidence=0.85
            ),
            FixPattern(
                vulnerability_type="command_injection",
                language="python",
                pattern_name="os_system_to_subprocess",
                description="Replace os.system with subprocess",
                vulnerable_pattern=r"os\.system\s*\(",
                fixed_pattern="subprocess.run([",
                explanation="Use subprocess.run with list arguments to prevent injection",
                confidence=0.90
            ),
            FixPattern(
                vulnerability_type="command_injection",
                language="python",
                pattern_name="shell_true_to_false",
                description="Remove shell=True from subprocess",
                vulnerable_pattern=r"shell\s*=\s*True",
                fixed_pattern="shell=False",
                explanation="Disable shell interpretation to prevent command injection",
                confidence=0.95
            ),
        ]
    
    def _sql_injection_patterns(self) -> List[FixPattern]:
        """SQL injection fix patterns"""
        return [
            FixPattern(
                vulnerability_type="sql_injection",
                language="python",
                pattern_name="string_concatenation_to_parameterized",
                description="Use parameterized queries instead of string concatenation",
                vulnerable_pattern=r"(['\"]).*?(SELECT|INSERT|UPDATE|DELETE).*?\1\s*\+\s*\w+",
                fixed_pattern="# Use parameterized query instead of string concatenation\ncursor.execute(\"SELECT * FROM users WHERE id = ?\", (user_id,))",
                explanation="Use parameterized queries with placeholders to prevent SQL injection",
                confidence=0.92
            ),
            FixPattern(
                vulnerability_type="sql_injection",
                language="python",
                pattern_name="sql_with_plus_operator",
                description="Replace string concatenation with parameterized query",
                vulnerable_pattern=r".*=.*['\"].*SQL.*['\"].*\+",
                fixed_pattern="# Use parameterized query\ncursor.execute(\"SELECT * FROM users WHERE id = ?\", (user_id,))",
                explanation="Never concatenate user input into SQL queries",
                confidence=0.90
            ),
            FixPattern(
                vulnerability_type="sql_injection",
                language="python",
                pattern_name="format_to_parameterized",
                description="Replace string formatting with parameterized queries",
                vulnerable_pattern=r"\.format\s*\(|%\s*\(",
                fixed_pattern="# Use parameterized query\ncursor.execute(\"SELECT * FROM users WHERE id = ?\", (user_id,))",
                explanation="Use parameterized queries instead of string formatting",
                confidence=0.90
            ),
            FixPattern(
                vulnerability_type="sql_injection",
                language="python",
                pattern_name="fstring_to_parameterized",
                description="Replace f-strings with parameterized queries",
                vulnerable_pattern=r"f['\"].*\{.*\}",
                fixed_pattern="# Use parameterized query\ncursor.execute(\"SELECT * FROM users WHERE id = ?\", (user_id,))",
                explanation="Never use f-strings or string interpolation for SQL queries",
                confidence=0.90
            ),
            FixPattern(
                vulnerability_type="sql_injection",
                language="java",
                pattern_name="statement_to_prepared",
                description="Use PreparedStatement",
                vulnerable_pattern=r"Statement\s+\w+\s*=",
                fixed_pattern="PreparedStatement stmt = conn.prepareStatement(\"SELECT * FROM users WHERE id = ?\");\nstmt.setInt(1, userId);",
                explanation="Use PreparedStatement with parameter binding",
                confidence=0.92
            ),
            FixPattern(
                vulnerability_type="sql_injection",
                language="php",
                pattern_name="concat_to_prepared",
                description="Use prepared statements in PHP",
                vulnerable_pattern=r"\$query\s*=\s*['\"].*\.\s*\$",
                fixed_pattern="$stmt = $pdo->prepare(\"SELECT * FROM users WHERE id = ?\");\n$stmt->execute([$userId]);",
                explanation="Use PDO prepared statements",
                confidence=0.90
            ),
        ]
    
    def _xss_patterns(self) -> List[FixPattern]:
        """XSS fix patterns"""
        return [
            FixPattern(
                vulnerability_type="xss",
                language="javascript",
                pattern_name="innerhtml_to_textcontent",
                description="Use textContent instead of innerHTML",
                vulnerable_pattern=r"\.innerHTML\s*=",
                fixed_pattern=".textContent =",
                explanation="Use textContent to prevent HTML injection",
                confidence=0.88
            ),
            FixPattern(
                vulnerability_type="xss",
                language="python",
                pattern_name="add_html_escape",
                description="Add HTML escaping",
                vulnerable_pattern=r"return\s+.*\+.*",
                fixed_pattern="from html import escape\nreturn escape(user_input)",
                explanation="Escape HTML special characters",
                confidence=0.85
            ),
            FixPattern(
                vulnerability_type="xss",
                language="java",
                pattern_name="add_owasp_encoder",
                description="Use OWASP encoder",
                vulnerable_pattern=r"response\.getWriter\(\)\.write\(",
                fixed_pattern="response.getWriter().write(Encode.forHtml(userInput))",
                explanation="Use OWASP Java Encoder for HTML context",
                confidence=0.87
            ),
        ]
    
    def _path_traversal_patterns(self) -> List[FixPattern]:
        """Path traversal fix patterns"""
        return [
            FixPattern(
                vulnerability_type="path_traversal",
                language="python",
                pattern_name="path_concatenation_fix",
                description="Validate and normalize file paths",
                vulnerable_pattern=r".*['\"][/\\].*['\"].*\+.*",
                fixed_pattern="# Secure path handling\nimport os\nfrom pathlib import Path\n\nBASE_DIR = Path('/safe/directory')\nsafe_path = (BASE_DIR / user_input).resolve()\nif not safe_path.is_relative_to(BASE_DIR):\n    raise ValueError('Path traversal detected')\nwith open(safe_path, 'r') as f:\n    content = f.read()",
                explanation="Use pathlib and validate paths stay within allowed directory",
                confidence=0.92
            ),
            FixPattern(
                vulnerability_type="path_traversal",
                language="java",
                pattern_name="add_path_canonicalization",
                description="Use canonical paths",
                vulnerable_pattern=r"new\s+File\s*\(",
                fixed_pattern="// Secure path handling\nFile baseDir = new File(\"/safe/directory\").getCanonicalFile();\nFile requestedFile = new File(baseDir, userInput).getCanonicalFile();\nif (!requestedFile.getPath().startsWith(baseDir.getPath())) {\n    throw new SecurityException(\"Path traversal detected\");\n}\n// Use requestedFile safely",
                explanation="Use canonical paths and validate against base directory",
                confidence=0.92
            ),
            FixPattern(
                vulnerability_type="path_traversal",
                language="php",
                pattern_name="php_path_validation",
                description="Validate paths in PHP",
                vulnerable_pattern=r".*\$.*['\"][/\\].*['\"].*\.",
                fixed_pattern="// Secure path handling\n$baseDir = realpath('/safe/directory');\n$requestedPath = realpath($baseDir . '/' . $userInput);\nif (strpos($requestedPath, $baseDir) !== 0) {\n    throw new Exception('Path traversal detected');\n}\n// Use $requestedPath safely",
                explanation="Use realpath() and validate paths in PHP",
                confidence=0.90
            ),
        ]
    
    def _memory_leak_patterns(self) -> List[FixPattern]:
        """Memory leak fix patterns"""
        return [
            FixPattern(
                vulnerability_type="memory_leak",
                language="c",
                pattern_name="add_free",
                description="Add missing free()",
                vulnerable_pattern=r"malloc\s*\(",
                fixed_pattern="// Ensure free() is called before function returns\nfree(ptr);",
                explanation="Always free allocated memory",
                confidence=0.80
            ),
            FixPattern(
                vulnerability_type="memory_leak",
                language="cpp",
                pattern_name="raw_ptr_to_smart_ptr",
                description="Use smart pointers",
                vulnerable_pattern=r"new\s+\w+",
                fixed_pattern="std::unique_ptr<Type> ptr = std::make_unique<Type>()",
                explanation="Use smart pointers for automatic memory management",
                confidence=0.88
            ),
        ]
    
    def _null_pointer_patterns(self) -> List[FixPattern]:
        """Null pointer fix patterns"""
        return [
            FixPattern(
                vulnerability_type="null_pointer",
                language="c",
                pattern_name="add_null_check",
                description="Add null pointer check",
                vulnerable_pattern=r"(\w+)\s*->\s*\w+",
                fixed_pattern="if ({0} == NULL) {{\n    // Handle error\n    return;\n}}\n{0}->",
                explanation="Check for NULL before dereferencing",
                confidence=0.85
            ),
            FixPattern(
                vulnerability_type="null_pointer",
                language="java",
                pattern_name="add_null_check_java",
                description="Add null check in Java",
                vulnerable_pattern=r"(\w+)\.(\w+)\(",
                fixed_pattern="if ({0} != null) {{\n    {0}.{1}(",
                explanation="Check for null before method call",
                confidence=0.85
            ),
        ]
    
    def _hardcoded_credentials_patterns(self) -> List[FixPattern]:
        """Hardcoded credentials fix patterns"""
        return [
            FixPattern(
                vulnerability_type="hardcoded_credentials",
                language="python",
                pattern_name="env_variable",
                description="Use environment variables",
                vulnerable_pattern=r"password\s*=\s*['\"].*['\"]",
                fixed_pattern="import os\npassword = os.environ.get('DB_PASSWORD')",
                explanation="Store credentials in environment variables",
                confidence=0.95
            ),
            FixPattern(
                vulnerability_type="hardcoded_credentials",
                language="java",
                pattern_name="properties_file",
                description="Use configuration file",
                vulnerable_pattern=r"String\s+password\s*=\s*\".*\"",
                fixed_pattern="Properties props = new Properties();\nprops.load(new FileInputStream(\"config.properties\"));\nString password = props.getProperty(\"db.password\");",
                explanation="Store credentials in external configuration",
                confidence=0.90
            ),
        ]
    
    def get_patterns(self, vulnerability_type: str, language: str = None) -> List[FixPattern]:
        """Get fix patterns for vulnerability type and language"""
        patterns = self.patterns.get(vulnerability_type, [])
        
        if language:
            patterns = [p for p in patterns if p.language == language]
        
        return sorted(patterns, key=lambda x: x.confidence, reverse=True)
    
    def get_all_patterns(self) -> Dict[str, List[FixPattern]]:
        """Get all fix patterns"""
        return self.patterns
    
    def get_supported_types(self) -> List[str]:
        """Get list of supported vulnerability types"""
        return list(self.patterns.keys())
    
    def get_supported_languages(self, vulnerability_type: str = None) -> List[str]:
        """Get list of supported languages"""
        if vulnerability_type:
            patterns = self.patterns.get(vulnerability_type, [])
            return list(set(p.language for p in patterns))
        
        all_languages = set()
        for patterns in self.patterns.values():
            all_languages.update(p.language for p in patterns)
        return sorted(all_languages)
