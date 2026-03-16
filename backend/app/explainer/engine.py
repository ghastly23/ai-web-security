"""
Main security explanation engine.
"""

from typing import Dict, Any, Optional

from app.core.logging import logger
from app.explainer.cwe_mapper import CWEMapper
from app.explainer.severity import SeverityAssessor
from app.explainer.scenarios import ScenarioGenerator
from app.explainer.templates import ExplanationTemplates


class SecurityExplainer:
    """Comprehensive security explanation engine."""
    
    def __init__(self):
        """Initialize security explainer."""
        self.cwe_mapper = CWEMapper()
        self.severity_assessor = SeverityAssessor()
        self.scenario_generator = ScenarioGenerator()
        self.templates = ExplanationTemplates()
        
        logger.info("SecurityExplainer initialized")
    
    def explain(
        self,
        vulnerability_type: str,
        code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        include_scenarios: bool = True,
        include_cwe: bool = True
    ) -> Dict[str, Any]:
        """
        Generate comprehensive explanation for vulnerability.
        
        Args:
            vulnerability_type: Type of vulnerability
            code: Optional code snippet
            context: Additional context
            include_scenarios: Include attack scenarios
            include_cwe: Include CWE information
            
        Returns:
            Dict: Comprehensive explanation
        """
        logger.info(f"Generating explanation for {vulnerability_type}")
        
        context = context or {}
        
        # Get severity assessment
        severity_info = self.severity_assessor.assess(vulnerability_type, context)
        
        # Get explanation template
        template = self.templates.get_template(vulnerability_type)
        
        # Build explanation
        explanation = {
            "vulnerability_type": vulnerability_type,
            "severity": severity_info,
            "summary": template["summary"],
            "technical_details": template["technical_details"],
            "why_dangerous": template["why_dangerous"],
            "remediation": {
                "steps": template["how_to_fix"],
                "checklist": template["prevention_checklist"]
            }
        }
        
        # Add code examples if available
        if "code_example_vulnerable" in template:
            explanation["examples"] = {
                "vulnerable": template["code_example_vulnerable"],
                "secure": template.get("code_example_secure")
            }
        
        # Add CWE information
        if include_cwe:
            cwe_info = self._get_cwe_info(vulnerability_type)
            if cwe_info:
                explanation["cwe"] = cwe_info
        
        # Add attack scenarios
        if include_scenarios:
            scenario = self.scenario_generator.generate(vulnerability_type, context)
            explanation["attack_scenario"] = scenario
            
            # Add mitigation timeline
            timeline = self.scenario_generator.get_mitigation_timeline(
                severity_info["severity"]
            )
            explanation["mitigation_timeline"] = timeline
        
        # Add context-specific information
        if code:
            explanation["affected_code"] = self._analyze_code_snippet(code)
        
        if context.get("file_path"):
            explanation["location"] = {
                "file": context["file_path"],
                "line": context.get("line_number"),
                "function": context.get("function_name")
            }
        
        return explanation
    
    def _get_cwe_info(self, vulnerability_type: str) -> Optional[Dict[str, Any]]:
        """Get CWE information for vulnerability type."""
        # Map vulnerability type to CWE
        cwe_mapping = {
            "buffer_overflow": "CWE-120",
            "command_injection": "CWE-78",
            "sql_injection": "CWE-89",
            "xss": "CWE-79",
            "path_traversal": "CWE-22",
            "memory_leak": "CWE-401",
            "null_pointer": "CWE-476",
            "hardcoded_secret": "CWE-798",
            "insecure_deserialization": "CWE-502",
            "race_condition": "CWE-362"
        }
        
        cwe_id = cwe_mapping.get(vulnerability_type)
        if not cwe_id:
            return None
        
        cwe_info = self.cwe_mapper.get_cwe_info(cwe_id)
        if not cwe_info:
            return None
        
        return {
            "id": cwe_info.cwe_id,
            "name": cwe_info.name,
            "description": cwe_info.description,
            "detection_methods": cwe_info.detection_methods,
            "consequences": cwe_info.common_consequences,
            "affected_resources": cwe_info.affected_resources,
            "references": cwe_info.references
        }
    
    def _analyze_code_snippet(self, code: str) -> Dict[str, Any]:
        """Analyze code snippet for additional context."""
        return {
            "length": len(code),
            "lines": len(code.split("\n")),
            "snippet": code[:200] + "..." if len(code) > 200 else code
        }
    
    def generate_report(
        self,
        vulnerability_type: str,
        context: Optional[Dict[str, Any]] = None,
        format: str = "markdown"
    ) -> str:
        """
        Generate formatted report.
        
        Args:
            vulnerability_type: Type of vulnerability
            context: Additional context
            format: Output format (markdown, html, text)
            
        Returns:
            str: Formatted report
        """
        explanation = self.explain(vulnerability_type, context=context)
        
        if format == "markdown":
            return self._format_markdown(explanation)
        elif format == "html":
            return self._format_html(explanation)
        else:
            return self._format_text(explanation)
    
    def _format_markdown(self, explanation: Dict[str, Any]) -> str:
        """Format explanation as markdown."""
        md = f"# {explanation['vulnerability_type'].replace('_', ' ').title()}\n\n"
        
        # Severity
        severity = explanation['severity']
        md += f"**Severity:** {severity['severity'].upper()} (Score: {severity['score']}/10)\n\n"
        md += f"**Risk Level:** {severity['risk_level']}\n\n"
        
        # Summary
        md += f"## Summary\n\n{explanation['summary']}\n\n"
        
        # Technical Details
        md += f"## Technical Details\n\n{explanation['technical_details']}\n\n"
        
        # Why Dangerous
        md += f"## Why This Is Dangerous\n\n{explanation['why_dangerous']}\n\n"
        
        # CWE Information
        if 'cwe' in explanation:
            cwe = explanation['cwe']
            md += f"## CWE Information\n\n"
            md += f"**{cwe['id']}:** {cwe['name']}\n\n"
            md += f"{cwe['description']}\n\n"
        
        # Attack Scenario
        if 'attack_scenario' in explanation:
            scenario = explanation['attack_scenario']
            md += f"## Attack Scenario\n\n"
            md += f"### {scenario['title']}\n\n"
            md += "**Attack Steps:**\n"
            for i, step in enumerate(scenario['steps'], 1):
                md += f"{i}. {step}\n"
            md += "\n"
        
        # Remediation
        md += "## How to Fix\n\n"
        for step in explanation['remediation']['steps']:
            md += f"- {step}\n"
        md += "\n"
        
        # Examples
        if 'examples' in explanation:
            examples = explanation['examples']
            md += "## Code Examples\n\n"
            md += "### Vulnerable Code\n```\n"
            md += examples['vulnerable']
            md += "\n```\n\n"
            if examples.get('secure'):
                md += "### Secure Code\n```\n"
                md += examples['secure']
                md += "\n```\n\n"
        
        # Prevention Checklist
        md += "## Prevention Checklist\n\n"
        for item in explanation['remediation']['checklist']:
            md += f"- [ ] {item}\n"
        
        return md
    
    def _format_html(self, explanation: Dict[str, Any]) -> str:
        """Format explanation as HTML."""
        # Simplified HTML formatting
        html = f"<h1>{explanation['vulnerability_type'].replace('_', ' ').title()}</h1>"
        html += f"<p><strong>Severity:</strong> {explanation['severity']['severity']}</p>"
        html += f"<p>{explanation['summary']}</p>"
        return html
    
    def _format_text(self, explanation: Dict[str, Any]) -> str:
        """Format explanation as plain text."""
        text = f"{explanation['vulnerability_type'].replace('_', ' ').title()}\n"
        text += "=" * 60 + "\n\n"
        text += f"Severity: {explanation['severity']['severity']}\n\n"
        text += f"{explanation['summary']}\n\n"
        return text
