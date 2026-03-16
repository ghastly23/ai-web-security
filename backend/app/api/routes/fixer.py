"""
Fix Suggestion API Routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from app.fixer import FixEngine
from app.core.logging import logger
router = APIRouter(prefix="/fixer", tags=["Fix Suggestions"])

# Initialize fix engine
fix_engine = FixEngine()


class FixRequest(BaseModel):
    """Fix generation request"""
    code: str = Field(..., description="Vulnerable code snippet")
    vulnerability_type: str = Field(..., description="Type of vulnerability")
    language: str = Field(..., description="Programming language")
    line_number: Optional[int] = Field(None, description="Line number of vulnerability")
    max_fixes: int = Field(3, ge=1, le=10, description="Maximum number of fixes to generate")


class GitHubSuggestionRequest(BaseModel):
    """GitHub suggestion request"""
    code: str = Field(..., description="Vulnerable code snippet")
    vulnerability_type: str = Field(..., description="Type of vulnerability")
    language: str = Field(..., description="Programming language")
    line_number: int = Field(..., description="Line number of vulnerability")
    file_path: str = Field(..., description="File path")


@router.post("/generate")
async def generate_fixes(request: FixRequest) -> Dict[str, Any]:
    """
    Generate fixes for vulnerable code
    
    Returns multiple fix options with validation results.
    """
    try:
        logger.info(
            f"Generating fixes for {request.vulnerability_type} in {request.language}"
        )
        
        validated_fixes = fix_engine.generate_and_validate_fixes(
            code=request.code,
            vulnerability_type=request.vulnerability_type,
            language=request.language,
            line_number=request.line_number,
            max_fixes=request.max_fixes
        )
        
        if not validated_fixes:
            return {
                "success": False,
                "message": "No fixes available for this vulnerability",
                "fixes": []
            }
        
        # Format response
        fixes_data = []
        for vf in validated_fixes:
            fixes_data.append({
                "fix_id": vf.fix.fix_id,
                "description": vf.fix.description,
                "explanation": vf.fix.explanation,
                "confidence": vf.fix.confidence,
                "pattern_used": vf.fix.pattern_used,
                "original_code": vf.fix.original_code,
                "fixed_code": vf.fix.fixed_code,
                "diff": vf.fix.diff,
                "line_start": vf.fix.line_start,
                "line_end": vf.fix.line_end,
                "validation": {
                    "is_valid": vf.validation.is_valid,
                    "syntax_valid": vf.validation.syntax_valid,
                    "quality_score": vf.validation.quality_score,
                    "issues": vf.validation.issues,
                    "warnings": vf.validation.warnings,
                    "suggestions": vf.validation.suggestions
                },
                "is_recommended": vf.is_recommended,
                "overall_confidence": vf.overall_confidence
            })
        
        logger.info(f"Generated {len(fixes_data)} fixes")
        
        return {
            "success": True,
            "total_fixes": len(fixes_data),
            "fixes": fixes_data
        }
    
    except Exception as e:
        logger.error(f"Error generating fixes: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/best")
async def get_best_fix(request: FixRequest) -> Dict[str, Any]:
    """
    Get the best fix for vulnerable code
    
    Returns the highest confidence fix with validation.
    """
    try:
        logger.info(
            f"Getting best fix for {request.vulnerability_type} in {request.language}"
        )
        
        best_fix = fix_engine.get_best_fix(
            code=request.code,
            vulnerability_type=request.vulnerability_type,
            language=request.language,
            line_number=request.line_number
        )
        
        if not best_fix:
            return {
                "success": False,
                "message": "No fix available",
                "fix": None
            }
        
        return {
            "success": True,
            "fix": {
                "fix_id": best_fix.fix.fix_id,
                "description": best_fix.fix.description,
                "explanation": best_fix.fix.explanation,
                "confidence": best_fix.fix.confidence,
                "pattern_used": best_fix.fix.pattern_used,
                "original_code": best_fix.fix.original_code,
                "fixed_code": best_fix.fix.fixed_code,
                "diff": best_fix.fix.diff,
                "line_start": best_fix.fix.line_start,
                "line_end": best_fix.fix.line_end,
                "validation": {
                    "is_valid": best_fix.validation.is_valid,
                    "syntax_valid": best_fix.validation.syntax_valid,
                    "quality_score": best_fix.validation.quality_score,
                    "issues": best_fix.validation.issues,
                    "warnings": best_fix.validation.warnings,
                    "suggestions": best_fix.validation.suggestions
                },
                "is_recommended": best_fix.is_recommended,
                "overall_confidence": best_fix.overall_confidence
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting best fix: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report")
async def generate_fix_report(request: FixRequest) -> Dict[str, Any]:
    """
    Generate comprehensive fix report
    
    Returns detailed report with all fix options and analysis.
    """
    try:
        logger.info(
            f"Generating fix report for {request.vulnerability_type} in {request.language}"
        )
        
        report = fix_engine.generate_fix_report(
            code=request.code,
            vulnerability_type=request.vulnerability_type,
            language=request.language,
            line_number=request.line_number
        )
        
        return report
    
    except Exception as e:
        logger.error(f"Error generating fix report: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/github-suggestion")
async def generate_github_suggestion(request: GitHubSuggestionRequest) -> Dict[str, Any]:
    """
    Generate GitHub suggestion comment
    
    Returns markdown formatted suggestion for GitHub PR comments.
    """
    try:
        logger.info(
            f"Generating GitHub suggestion for {request.vulnerability_type}"
        )
        
        suggestion = fix_engine.generate_github_suggestion(
            code=request.code,
            vulnerability_type=request.vulnerability_type,
            language=request.language,
            line_number=request.line_number,
            file_path=request.file_path
        )
        
        if not suggestion:
            return {
                "success": False,
                "message": "No recommended fix available",
                "suggestion": None
            }
        
        return {
            "success": True,
            "suggestion": suggestion,
            "file_path": request.file_path,
            "line_number": request.line_number
        }
    
    except Exception as e:
        logger.error(f"Error generating GitHub suggestion: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-types")
async def get_supported_types() -> Dict[str, Any]:
    """Get list of supported vulnerability types"""
    try:
        types = fix_engine.get_supported_types()
        
        return {
            "total": len(types),
            "types": types
        }
    
    except Exception as e:
        logger.error(f"Error getting supported types: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-languages")
async def get_supported_languages(vulnerability_type: Optional[str] = None) -> Dict[str, Any]:
    """Get list of supported languages"""
    try:
        languages = fix_engine.get_supported_languages(vulnerability_type)
        
        return {
            "total": len(languages),
            "languages": languages,
            "vulnerability_type": vulnerability_type
        }
    
    except Exception as e:
        logger.error(f"Error getting supported languages: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_statistics() -> Dict[str, Any]:
    """Get fix engine statistics"""
    try:
        stats = fix_engine.get_fix_statistics()
        
        return {
            "success": True,
            "statistics": stats
        }
    
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
