"""
Security explanation engine module initialization.
"""

from app.explainer.engine import SecurityExplainer
from app.explainer.cwe_mapper import CWEMapper, CWEInfo
from app.explainer.severity import SeverityAssessor, SeverityLevel
from app.explainer.scenarios import ScenarioGenerator
from app.explainer.templates import ExplanationTemplates

__all__ = [
    "SecurityExplainer",
    "CWEMapper",
    "CWEInfo",
    "SeverityAssessor",
    "SeverityLevel",
    "ScenarioGenerator",
    "ExplanationTemplates"
]
