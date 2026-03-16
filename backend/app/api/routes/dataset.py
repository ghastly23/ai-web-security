"""
Dataset management API endpoints.
"""

from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.core.config import settings
from app.core.logging import logger
from app.dataset import DatasetService, DatasetInfo, DatasetStats


router = APIRouter(prefix="/datasets", tags=["Datasets"])

dataset_service = DatasetService(
    data_dir=Path("data/raw"),
    cache_dir=Path("data/cache")
)


class DatasetListResponse(BaseModel):
    """Response model for dataset list."""
    
    datasets: List[str]
    total: int


class DatasetLoadRequest(BaseModel):
    """Request model for loading dataset."""
    
    dataset_name: str
    limit: Optional[int] = None


class SampleResponse(BaseModel):
    """Response model for code sample."""
    
    id: str
    code: str
    language: str
    is_vulnerable: bool
    vulnerability_type: Optional[str]
    severity: Optional[str]


@router.get(
    "",
    response_model=DatasetListResponse,
    summary="List available datasets"
)
async def list_datasets() -> DatasetListResponse:
    """
    List all available datasets.
    
    Returns:
        DatasetListResponse: List of dataset names
    """
    logger.info("Listing available datasets")
    
    datasets = list(dataset_service.SUPPORTED_DATASETS.keys())
    
    return DatasetListResponse(
        datasets=datasets,
        total=len(datasets)
    )


@router.get(
    "/{dataset_name}/info",
    response_model=DatasetInfo,
    summary="Get dataset information"
)
async def get_dataset_info(dataset_name: str) -> DatasetInfo:
    """
    Get information about a specific dataset.
    
    Args:
        dataset_name: Name of the dataset
        
    Returns:
        DatasetInfo: Dataset metadata and statistics
    """
    logger.info(f"Getting info for dataset: {dataset_name}")
    
    try:
        info = dataset_service.get_dataset_info(dataset_name)
        return info
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset file not found: {dataset_name}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/{dataset_name}/samples",
    response_model=List[SampleResponse],
    summary="Get dataset samples"
)
async def get_dataset_samples(
    dataset_name: str,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
) -> List[SampleResponse]:
    """
    Get samples from a dataset.
    
    Args:
        dataset_name: Name of the dataset
        limit: Maximum number of samples to return
        offset: Number of samples to skip
        
    Returns:
        List[SampleResponse]: List of code samples
    """
    logger.info(f"Getting samples from {dataset_name}: limit={limit}, offset={offset}")
    
    try:
        loader = dataset_service.load_dataset(dataset_name)
        
        samples = []
        for idx, sample in enumerate(loader.load()):
            if idx < offset:
                continue
            if len(samples) >= limit:
                break
            
            samples.append(SampleResponse(
                id=sample.id,
                code=sample.code[:500] + "..." if len(sample.code) > 500 else sample.code,
                language=sample.language,
                is_vulnerable=sample.is_vulnerable,
                vulnerability_type=sample.vulnerability_type.value if sample.vulnerability_type else None,
                severity=sample.severity.value if sample.severity else None
            ))
        
        return samples
    
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset file not found: {dataset_name}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/{dataset_name}/stats",
    response_model=DatasetStats,
    summary="Get dataset statistics"
)
async def get_dataset_statistics(
    dataset_name: str,
    sample_size: int = Query(1000, ge=100, le=10000)
) -> DatasetStats:
    """
    Calculate statistics for a dataset.
    
    Args:
        dataset_name: Name of the dataset
        sample_size: Number of samples to analyze
        
    Returns:
        DatasetStats: Detailed dataset statistics
    """
    logger.info(f"Calculating statistics for {dataset_name}")
    
    try:
        loader = dataset_service.load_dataset(dataset_name)
        
        samples = []
        for idx, sample in enumerate(loader.load()):
            if idx >= sample_size:
                break
            samples.append(sample)
        
        stats = dataset_service.calculate_statistics(samples)
        return stats
    
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset file not found: {dataset_name}"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
