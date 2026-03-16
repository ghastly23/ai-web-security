"""
Machine Learning configuration.
"""

from typing import Optional
from pydantic import BaseModel, Field


class ModelConfig(BaseModel):
    """Configuration for ML models."""
    
    # Model Architecture
    model_name: str = Field(
        default="microsoft/codebert-base",
        description="HuggingFace model name"
    )
    num_labels: int = Field(default=2, description="Number of output labels")
    hidden_size: int = Field(default=768, description="Hidden layer size")
    dropout: float = Field(default=0.1, ge=0.0, le=1.0, description="Dropout rate")
    
    # Tokenization
    max_length: int = Field(default=512, description="Maximum sequence length")
    truncation: bool = Field(default=True, description="Enable truncation")
    padding: str = Field(default="max_length", description="Padding strategy")
    
    # Training
    batch_size: int = Field(default=16, ge=1, description="Training batch size")
    eval_batch_size: int = Field(default=32, ge=1, description="Evaluation batch size")
    learning_rate: float = Field(default=2e-5, gt=0.0, description="Learning rate")
    num_epochs: int = Field(default=5, ge=1, description="Number of training epochs")
    warmup_steps: int = Field(default=500, ge=0, description="Warmup steps")
    weight_decay: float = Field(default=0.01, ge=0.0, description="Weight decay")
    
    # Optimization
    gradient_accumulation_steps: int = Field(
        default=1,
        ge=1,
        description="Gradient accumulation steps"
    )
    max_grad_norm: float = Field(default=1.0, gt=0.0, description="Max gradient norm")
    
    # Evaluation
    eval_steps: int = Field(default=500, ge=1, description="Evaluation frequency")
    save_steps: int = Field(default=1000, ge=1, description="Checkpoint save frequency")
    logging_steps: int = Field(default=100, ge=1, description="Logging frequency")
    
    # Paths
    output_dir: str = Field(default="model_weights", description="Output directory")
    cache_dir: Optional[str] = Field(default=None, description="Cache directory")
    
    # Device
    device: str = Field(default="cpu", description="Training device (cpu/cuda)")
    
    # Early Stopping
    early_stopping_patience: int = Field(
        default=3,
        ge=1,
        description="Early stopping patience"
    )
    early_stopping_threshold: float = Field(
        default=0.001,
        ge=0.0,
        description="Early stopping threshold"
    )
    
    # Seed
    seed: int = Field(default=42, description="Random seed")


# Default configuration
default_config = ModelConfig()
