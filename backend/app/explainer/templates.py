"""
Explanation templates for vulnerabilities.
"""

from typing import Dict, Any, List

from app.core.logging import logger


class ExplanationTemplates:
    """Templates for vulnerability explanations."""
    
    # Detailed explanation templates
    TEMPLATES = {
        "buffer_overflow": {
            "summary": "A buffer overflow occurs when data written to a buffer exceeds its allocated size, potentially overwriting adjacent memory.",
            "technical_details": (
                "This vulnerability arises from using unsafe functions like strcpy(), strcat(), "
                "or sprintf() that don't perform bounds checking. When input exceeds the buffer "
                "size, it overwrites adjacent memory locations, which can include return addresses, "
                "function pointers, or other critical data structures."
            ),
            "why_dangerous": (
                "Buffer overflows are extremely dangerous because they can lead to arbitrary code "
                "execution. Attackers can craft inputs that overwrite return addresses to redirect "
                "program execution to malicious code. This is one of the most common exploitation "
                "techniques and has been responsible for countless security breaches."
            ),
            "how_to_fix": [
                "Replace unsafe functions with safe alternatives (strncpy, strncat, snprintf)",
                "Always validate input length before copying",
                "Use modern languages with automatic bounds checking",
                "Enable compiler protections (stack canaries, ASLR, DEP)",
                "Perform thorough input validation"
            ],
            "code_example_vulnerable": '''void copy_data(char *dest, char *src) {
    strcpy(dest, src);  // Vulnerable!
}''',
            "code_example_secure": '''void copy_data(char *dest, char *src, size_t dest_size) {
    if (strlen(src) >= dest_size) {
        // Handle error
        return;
    }
    strncpy(dest, src, dest_size - 1);
    dest[dest_size - 1] = '\\0';  // Ensure null termination
}''',
            "prevention_checklist": [
                "Use safe string functions",
                "Validate all input lengths",
                "Enable compiler security features",
                "Use static analysis tools",
                "Conduct security code reviews"
            ]
        },
        "command_injection": {
            "summary": "Command injection allows attackers to execute arbitrary operating system commands through vulnerable application inputs.",
            "technical_details": (
                "This vulnerability occurs when an application passes unsafe user input to a system "
                "shell. Special characters like semicolons, pipes, and ampersands can be used to "
                "chain multiple commands or redirect output. Functions like system(), exec(), and "
                "popen() are particularly dangerous when used with user input."
            ),
            "why_dangerous": (
                "Command injection is critical because it provides direct access to the operating "
                "system with the application's privileges. Attackers can read sensitive files, "
                "install malware, create backdoors, or pivot to other systems. It's often a direct "
                "path to complete system compromise."
            ),
            "how_to_fix": [
                "Never pass user input directly to system commands",
                "Use parameterized APIs instead of shell commands",
                "Implement strict input validation with allowlists",
                "Escape shell metacharacters if shell use is unavoidable",
                "Run applications with minimal privileges"
            ],
            "code_example_vulnerable": '''void run_command(char *user_input) {
    char cmd[256];
    sprintf(cmd, "ls %s", user_input);  // Vulnerable!
    system(cmd);
}''',
            "code_example_secure": '''void run_command(char *user_input) {
    // Validate input against allowlist
    if (!is_valid_path(user_input)) {
        return;
    }
    // Use safe API instead of shell
    DIR *dir = opendir(user_input);
    // Process directory safely
}''',
            "prevention_checklist": [
                "Avoid system commands entirely",
                "Use language-specific APIs",
                "Validate input with allowlists",
                "Apply principle of least privilege",
                "Use sandboxing or containers"
            ]
        },
        "sql_injection": {
            "summary": "SQL injection allows attackers to manipulate database queries by injecting malicious SQL code through user inputs.",
            "technical_details": (
                "This vulnerability occurs when user input is concatenated directly into SQL queries "
                "without proper sanitization. Attackers can inject SQL syntax to modify query logic, "
                "bypass authentication, extract data, or even execute operating system commands "
                "through database features like xp_cmdshell."
            ),
            "why_dangerous": (
                "SQL injection can lead to complete database compromise. Attackers can extract all "
                "data, modify or delete records, bypass authentication, and potentially gain control "
                "of the database server. It's consistently ranked as one of the most critical web "
                "application vulnerabilities."
            ),
            "how_to_fix": [
                "Use parameterized queries (prepared statements)",
                "Use ORM frameworks that handle escaping",
                "Validate and sanitize all user input",
                "Apply principle of least privilege to database accounts",
                "Use stored procedures with proper parameter handling"
            ],
            "code_example_vulnerable": '''def get_user(username):
    query = f"SELECT * FROM users WHERE username = '{username}'"  # Vulnerable!
    return db.execute(query)''',
            "code_example_secure": '''def get_user(username):
    query = "SELECT * FROM users WHERE username = ?"
    return db.execute(query, (username,))  # Parameterized query''',
            "prevention_checklist": [
                "Always use parameterized queries",
                "Never concatenate user input into SQL",
                "Use ORM frameworks",
                "Implement input validation",
                "Apply least privilege principle"
            ]
        }
    }
    
    def __init__(self):
        """Initialize explanation templates."""
        logger.info(f"ExplanationTemplates initialized with {len(self.TEMPLATES)} templates")
    
    def get_template(self, vulnerability_type: str) -> Dict[str, Any]:
        """
        Get explanation template for vulnerability type.
        
        Args:
            vulnerability_type: Type of vulnerability
            
        Returns:
            Dict: Explanation template
        """
        return self.TEMPLATES.get(vulnerability_type, self._get_generic_template(vulnerability_type))
    
    def _get_generic_template(self, vulnerability_type: str) -> Dict[str, Any]:
        """Get generic template for unknown vulnerability types."""
        return {
            "summary": f"A {vulnerability_type.replace('_', ' ')} vulnerability has been detected.",
            "technical_details": (
                f"This {vulnerability_type.replace('_', ' ')} vulnerability could allow attackers "
                "to compromise the security of the application."
            ),
            "why_dangerous": (
                "This vulnerability could lead to unauthorized access, data breaches, or "
                "system compromise depending on the specific context."
            ),
            "how_to_fix": [
                "Review the affected code carefully",
                "Consult security best practices",
                "Implement proper input validation",
                "Use security-focused libraries",
                "Conduct security testing"
            ],
            "prevention_checklist": [
                "Follow secure coding guidelines",
                "Perform regular security audits",
                "Use automated security tools",
                "Keep dependencies updated"
            ]
        }
    
    def format_explanation(
        self,
        vulnerability_type: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Format complete explanation.
        
        Args:
            vulnerability_type: Type of vulnerability
            context: Additional context
            
        Returns:
            str: Formatted explanation
        """
        template = self.get_template(vulnerability_type)
        
        explanation = f"## {vulnerability_type.replace('_', ' ').title()}\n\n"
        explanation += f"**Summary:** {template['summary']}\n\n"
        explanation += f"### Technical Details\n{template['technical_details']}\n\n"
        explanation += f"### Why This Is Dangerous\n{template['why_dangerous']}\n\n"
        explanation += "### How to Fix\n"
        for fix in template['how_to_fix']:
            explanation += f"- {fix}\n"
        
        if 'code_example_vulnerable' in template:
            explanation += f"\n### Vulnerable Code Example\n```\n{template['code_example_vulnerable']}\n```\n"
        
        if 'code_example_secure' in template:
            explanation += f"\n### Secure Code Example\n```\n{template['code_example_secure']}\n```\n"
        
        explanation += "\n### Prevention Checklist\n"
        for item in template['prevention_checklist']:
            explanation += f"- [ ] {item}\n"
        
        return explanation
