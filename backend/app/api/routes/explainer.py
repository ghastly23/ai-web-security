"""
Security explanation API endpoints.
"""

from typing import Optional, List
from fastapi import APIRouter, HTTPException, status, Query
from pydantic import BaseModel, Field

from app.core.logging import logger
from app.explainer import SecurityExplainer, CWEMapper


router = APIRouter(prefix="/explainer", tags=["Explainer"])

# Initialize explainer
explainer = SecurityExplainer()
cwe_mapper = CWEMapper()


class ExplanationRequest(BaseModel):
    """Request model for explanation."""
    
    vulnerability_type: str = Field(..., description="Type of vulnerability")
    code: Optional[str] = Field(None, description="Code snippet")
    file_path: Optional[str] = Field(None, description="File path")
    line_number: Optional[int] = Field(None, description="Line number")
    function_name: Optional[str] = Field(None, description="Function name")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Detection confidence")
    include_scenarios: bool = Field(True, description="Include attack scenarios")
    include_cwe: bool = Field(True, description="Include CWE information")


class ReportRequest(BaseModel):
    """Request model for report generation."""
    
    vulnerability_type: str
    format: str = Field("markdown", description="Output format (markdown, html, text)")


@router.post(
    "/explain",
    summary="Get vulnerability explanation"
)
async def explain_vulnerability(request: ExplanationRequest) -> dict:
    """
    Get comprehensive explanation for a vulnerability.
    
    Args:
        request: Explanation request
        
    Returns:
        dict: Comprehensive explanation
    """
    logger.info(f"Explanation request for {request.vulnerability_type}")
    
    try:
        # Build context
        context = {}
        if request.file_path:
            context["file_path"] = request.file_path
        if request.line_number:
            context["line_number"] = request.line_number
        if request.function_name:
            context["function_name"] = request.function_name
        if request.confidence:
            context["confidence"] = request.confidence
        
        # Generate explanation
        explanation = explainer.explain(
            vulnerability_type=request.vulnerability_type,
            code=request.code,
            context=context,
            include_scenarios=request.include_scenarios,
            include_cwe=request.include_cwe
        )
        
        return explanation
    
    except Exception as e:
        logger.error(f"Explanation generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate explanation: {str(e)}"
        )


@router.post(
    "/report",
    summary="Generate formatted report"
)
async def generate_report(request: ReportRequest) -> dict:
    """
    Generate formatted vulnerability report.
    
    Args:
        request: Report request
        
    Returns:
        dict: Formatted report
    """
    logger.info(f"Report generation for {request.vulnerability_type}")
    
    try:
        report = explainer.generate_report(
            vulnerability_type=request.vulnerability_type,
            format=request.format
        )
        
        return {
            "vulnerability_type": request.vulnerability_type,
            "format": request.format,
            "report": report
        }
    
    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report: {str(e)}"
        )


@router.get(
    "/cwe/{cwe_id}",
    summary="Get CWE information"
)
async def get_cwe_info(cwe_id: str) -> dict:
    """
    Get information about a specific CWE.
    
    Args:
        cwe_id: CWE identifier (e.g., CWE-78)
        
    Returns:
        dict: CWE information
    """
    logger.info(f"CWE info request for {cwe_id}")
    
    cwe_info = cwe_mapper.get_cwe_info(cwe_id)
    
    if not cwe_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"CWE {cwe_id} not found"
        )
    
    return {
        "cwe_id": cwe_info.cwe_id,
        "name": cwe_info.name,
        "description": cwe_info.description,
        "severity": cwe_info.severity,
        "likelihood": cwe_info.likelihood,
        "impact": cwe_info.impact,
        "detection_methods": cwe_info.detection_methods,
        "common_consequences": cwe_info.common_consequences,
        "affected_resources": cwe_info.affected_resources,
        "references": cwe_info.references
    }


@router.get(
    "/cwe",
    summary="List all CWEs"
)
async def list_cwes(
    severity: Optional[str] = Query(None, description="Filter by severity")
) -> dict:
    """
    List all supported CWEs.
    
    Args:
        severity: Optional severity filter
        
    Returns:
        dict: List of CWEs
    """
    logger.info("CWE list request")
    
    if severity:
        cwes = cwe_mapper.get_by_severity(severity)
        cwe_list = [
            {
                "cwe_id": cwe.cwe_id,
                "name": cwe.name,
                "severity": cwe.severity
            }
            for cwe in cwes
        ]
    else:
        cwe_ids = cwe_mapper.get_all_cwes()
        cwe_list = []
        for cwe_id in cwe_ids:
            cwe_info = cwe_mapper.get_cwe_info(cwe_id)
            if cwe_info:
                cwe_list.append({
                    "cwe_id": cwe_info.cwe_id,
                    "name": cwe_info.name,
                    "severity": cwe_info.severity
                })
    
    return {
        "total": len(cwe_list),
        "cwes": cwe_list
    }


@router.get(
    "/vulnerability-types",
    summary="List supported vulnerability types"
)
async def list_vulnerability_types() -> dict:
    """
    List all supported vulnerability types.
    
    Returns:
        dict: List of vulnerability types
    """
    vulnerability_types = [
        {
            "type": "buffer_overflow",
            "name": "Buffer Overflow",
            "cwe": "CWE-120",
            "severity": "high"
        },
        {
            "type": "command_injection",
            "name": "OS Command Injection",
            "cwe": "CWE-78",
            "severity": "critical"
        },
        {
            "type": "sql_injection",
            "name": "SQL Injection",
            "cwe": "CWE-89",
            "severity": "critical"
        },
        {
            "type": "xss",
            "name": "Cross-Site Scripting",
            "cwe": "CWE-79",
            "severity": "medium"
        },
        {
            "type": "path_traversal",
            "name": "Path Traversal",
            "cwe": "CWE-22",
            "severity": "high"
        },
        {
            "type": "memory_leak",
            "name": "Memory Leak",
            "cwe": "CWE-401",
            "severity": "medium"
        },
        {
            "type": "null_pointer",
            "name": "NULL Pointer Dereference",
            "cwe": "CWE-476",
            "severity": "medium"
        },
        {
            "type": "hardcoded_secret",
            "name": "Hardcoded Credentials",
            "cwe": "CWE-798",
            "severity": "high"
        },
        {
            "type": "insecure_deserialization",
            "name": "Insecure Deserialization",
            "cwe": "CWE-502",
            "severity": "critical"
        },
        {
            "type": "race_condition",
            "name": "Race Condition",
            "cwe": "CWE-362",
            "severity": "medium"
        }
    ]
    
    return {
        "total": len(vulnerability_types),
        "types": vulnerability_types
    }
