"""
Code analysis API endpoints.
"""

from typing import Dict, Any
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.core.logging import logger
from app.analysis import (
    CodeParser,
    ASTAnalyzer,
    FeatureExtractor,
    CodeMetrics,
    ControlFlowAnalyzer
)


router = APIRouter(prefix="/analysis", tags=["Analysis"])


class AnalysisRequest(BaseModel):
    """Request model for code analysis."""
    
    code: str = Field(..., min_length=1, description="Source code to analyze")
    language: str = Field(..., description="Programming language")


class ASTAnalysisResponse(BaseModel):
    """Response model for AST analysis."""
    
    success: bool
    dangerous_calls: list
    unsafe_patterns: list
    complexity: int
    total_nodes: int
    function_count: int


class MetricsResponse(BaseModel):
    """Response model for code metrics."""
    
    cyclomatic_complexity: int
    lines_of_code: Dict[str, int]
    comment_ratio: float
    function_length: float
    nesting_depth: int
    maintainability_index: float
    quality_rating: str


class FeaturesResponse(BaseModel):
    """Response model for feature extraction."""
    
    features: Dict[str, Any]


class ControlFlowResponse(BaseModel):
    """Response model for control flow analysis."""
    
    success: bool
    node_count: int
    edge_count: int
    paths: Dict[str, int]
    has_cycles: bool
    unreachable_code: list


@router.post(
    "/ast",
    response_model=ASTAnalysisResponse,
    summary="Analyze AST for vulnerabilities"
)
async def analyze_ast(request: AnalysisRequest) -> ASTAnalysisResponse:
    """
    Analyze code AST for vulnerability patterns.
    
    Args:
        request: Analysis request
        
    Returns:
        ASTAnalysisResponse: AST analysis results
    """
    logger.info(f"AST analysis request: language={request.language}")
    
    try:
        analyzer = ASTAnalyzer()
        result = analyzer.analyze(request.code, request.language)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Analysis failed")
            )
        
        return ASTAnalysisResponse(**result)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AST analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post(
    "/metrics",
    response_model=MetricsResponse,
    summary="Calculate code metrics"
)
async def calculate_metrics(request: AnalysisRequest) -> MetricsResponse:
    """
    Calculate code complexity and quality metrics.
    
    Args:
        request: Analysis request
        
    Returns:
        MetricsResponse: Code metrics
    """
    logger.info(f"Metrics calculation request: language={request.language}")
    
    try:
        metrics_calc = CodeMetrics()
        metrics = metrics_calc.calculate(request.code, request.language)
        quality = metrics_calc.get_quality_rating(request.code, request.language)
        
        return MetricsResponse(
            **metrics,
            quality_rating=quality
        )
    
    except Exception as e:
        logger.error(f"Metrics calculation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Metrics calculation failed: {str(e)}"
        )


@router.post(
    "/features",
    response_model=FeaturesResponse,
    summary="Extract code features"
)
async def extract_features(request: AnalysisRequest) -> FeaturesResponse:
    """
    Extract features from code.
    
    Args:
        request: Analysis request
        
    Returns:
        FeaturesResponse: Extracted features
    """
    logger.info(f"Feature extraction request: language={request.language}")
    
    try:
        extractor = FeatureExtractor()
        features = extractor.extract(request.code, request.language)
        
        return FeaturesResponse(features=features)
    
    except Exception as e:
        logger.error(f"Feature extraction failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Feature extraction failed: {str(e)}"
        )


@router.post(
    "/control-flow",
    response_model=ControlFlowResponse,
    summary="Analyze control flow"
)
async def analyze_control_flow(request: AnalysisRequest) -> ControlFlowResponse:
    """
    Analyze code control flow.
    
    Args:
        request: Analysis request
        
    Returns:
        ControlFlowResponse: Control flow analysis
    """
    logger.info(f"Control flow analysis request: language={request.language}")
    
    try:
        analyzer = ControlFlowAnalyzer()
        result = analyzer.analyze(request.code, request.language)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Analysis failed")
            )
        
        return ControlFlowResponse(**result)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Control flow analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post(
    "/full",
    summary="Full code analysis"
)
async def full_analysis(request: AnalysisRequest) -> Dict[str, Any]:
    """
    Perform full code analysis (AST + metrics + features + control flow).
    
    Args:
        request: Analysis request
        
    Returns:
        Dict: Complete analysis results
    """
    logger.info(f"Full analysis request: language={request.language}")
    
    try:
        # AST analysis
        ast_analyzer = ASTAnalyzer()
        ast_result = ast_analyzer.analyze(request.code, request.language)
        
        # Metrics
        metrics_calc = CodeMetrics()
        metrics = metrics_calc.calculate(request.code, request.language)
        quality = metrics_calc.get_quality_rating(request.code, request.language)
        
        # Features
        extractor = FeatureExtractor()
        features = extractor.extract(request.code, request.language)
        
        # Control flow
        cf_analyzer = ControlFlowAnalyzer()
        cf_result = cf_analyzer.analyze(request.code, request.language)
        
        return {
            "ast_analysis": ast_result,
            "metrics": {**metrics, "quality_rating": quality},
            "features": features,
            "control_flow": cf_result
        }
    
    except Exception as e:
        logger.error(f"Full analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )
