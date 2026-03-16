"""
Model training API endpoints.
"""

from pathlib import Path
from typing import Optional, Dict, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, Field

from app.core.logging import logger
from app.dataset import DatasetService
from app.ml import ModelConfig, VulnerabilityTrainer


router = APIRouter(prefix="/training", tags=["Training"])

# Background executor for training
executor = ThreadPoolExecutor(max_workers=1)

# Training state
training_state = {
    "is_training": False,
    "current_epoch": 0,
    "total_epochs": 0,
    "status": "idle"
}


class TrainingRequest(BaseModel):
    """Request model for training."""
    
    dataset_name: str = Field(..., description="Dataset to use for training")
    train_split: float = Field(0.8, ge=0.1, le=0.9, description="Training split ratio")
    num_epochs: int = Field(5, ge=1, le=100, description="Number of epochs")
    batch_size: int = Field(16, ge=1, le=128, description="Batch size")
    learning_rate: float = Field(2e-5, gt=0.0, description="Learning rate")
    max_length: int = Field(512, ge=128, le=1024, description="Max sequence length")


class TrainingResponse(BaseModel):
    """Response model for training."""
    
    message: str
    job_id: str
    status: str


class TrainingStatusResponse(BaseModel):
    """Response model for training status."""
    
    is_training: bool
    current_epoch: int
    total_epochs: int
    status: str


class TrainingResultsResponse(BaseModel):
    """Response model for training results."""
    
    best_metrics: Dict[str, float]
    history: Dict[str, list]


@router.post(
    "/start",
    response_model=TrainingResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Start model training"
)
async def start_training(
    request: TrainingRequest,
    background_tasks: BackgroundTasks
) -> TrainingResponse:
    """
    Start model training in background.
    
    Args:
        request: Training configuration
        background_tasks: FastAPI background tasks
        
    Returns:
        TrainingResponse: Training job information
    """
    if training_state["is_training"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Training already in progress"
        )
    
    logger.info(f"Starting training with dataset: {request.dataset_name}")
    
    # Update state
    training_state["is_training"] = True
    training_state["total_epochs"] = request.num_epochs
    training_state["status"] = "starting"
    
    # Start training in background
    background_tasks.add_task(
        run_training,
        request.dataset_name,
        request.train_split,
        request.num_epochs,
        request.batch_size,
        request.learning_rate,
        request.max_length
    )
    
    return TrainingResponse(
        message="Training started",
        job_id="training_001",
        status="started"
    )


@router.get(
    "/status",
    response_model=TrainingStatusResponse,
    summary="Get training status"
)
async def get_training_status() -> TrainingStatusResponse:
    """
    Get current training status.
    
    Returns:
        TrainingStatusResponse: Current training state
    """
    return TrainingStatusResponse(**training_state)


@router.post(
    "/stop",
    summary="Stop training"
)
async def stop_training() -> Dict[str, str]:
    """
    Stop current training.
    
    Returns:
        Dict: Stop confirmation
    """
    if not training_state["is_training"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No training in progress"
        )
    
    training_state["status"] = "stopping"
    logger.info("Training stop requested")
    
    return {"message": "Training stop requested"}


async def run_training(
    dataset_name: str,
    train_split: float,
    num_epochs: int,
    batch_size: int,
    learning_rate: float,
    max_length: int
) -> None:
    """
    Run training in background.
    
    Args:
        dataset_name: Dataset name
        train_split: Training split ratio
        num_epochs: Number of epochs
        batch_size: Batch size
        learning_rate: Learning rate
        max_length: Max sequence length
    """
    try:
        training_state["status"] = "loading_data"
        
        # Load dataset
        dataset_service = DatasetService(
            data_dir=Path("data/raw"),
            cache_dir=Path("data/cache")
        )
        
        loader = dataset_service.load_dataset(dataset_name)
        samples = list(loader.load())
        
        # Preprocess
        samples = dataset_service.preprocess_samples(samples, clean=True, validate=True)
        
        # Split data
        split_idx = int(len(samples) * train_split)
        train_samples = samples[:split_idx]
        val_samples = samples[split_idx:]
        
        logger.info(f"Data loaded: {len(train_samples)} train, {len(val_samples)} val")
        
        # Configure model
        config = ModelConfig(
            num_epochs=num_epochs,
            batch_size=batch_size,
            learning_rate=learning_rate,
            max_length=max_length
        )
        
        # Train
        training_state["status"] = "training"
        trainer = VulnerabilityTrainer(config)
        
        results = trainer.train(train_samples, val_samples)
        
        training_state["status"] = "completed"
        logger.info("Training completed successfully")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        training_state["status"] = f"failed: {str(e)}"
    
    finally:
        training_state["is_training"] = False
        training_state["current_epoch"] = 0


@router.get(
    "/models",
    summary="List trained models"
)
async def list_models() -> Dict[str, Any]:
    """
    List available trained models.
    
    Returns:
        Dict: List of models
    """
    model_dir = Path("model_weights")
    
    if not model_dir.exists():
        return {"models": [], "total": 0}
    
    models = []
    for item in model_dir.iterdir():
        if item.is_dir():
            models.append({
                "name": item.name,
                "path": str(item),
                "has_checkpoint": (item / "checkpoint.pt").exists(),
                "has_model": (item / "model.pt").exists()
            })
    
    return {"models": models, "total": len(models)}
