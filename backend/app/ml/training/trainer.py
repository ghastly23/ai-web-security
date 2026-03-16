"""
Model trainer for vulnerability detection.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import torch
import torch.nn as nn
from torch.optim import AdamW
from transformers import get_linear_schedule_with_warmup
from tqdm import tqdm

from app.core.logging import logger
from app.dataset.models import CodeSample
from app.ml.config import ModelConfig
from app.ml.models import VulnerabilityClassifier
from app.ml.tokenization import CodeTokenizer
from app.ml.training.dataset import create_dataloaders
from app.ml.training.metrics import MetricsCalculator, MetricsTracker


class VulnerabilityTrainer:
    """Trainer for vulnerability detection model."""
    
    def __init__(self, config: ModelConfig):
        """
        Initialize trainer.
        
        Args:
            config: Model configuration
        """
        self.config = config
        self.device = torch.device(config.device)
        
        # Initialize components
        self.tokenizer = CodeTokenizer(config)
        self.model = VulnerabilityClassifier(config).to(self.device)
        self.metrics_calculator = MetricsCalculator()
        self.metrics_tracker = MetricsTracker()
        
        # Training components (initialized in train())
        self.optimizer = None
        self.scheduler = None
        
        logger.info(f"Trainer initialized on device: {self.device}")
        logger.info(f"Model parameters: {self.model.get_num_parameters()}")
    
    def train(
        self,
        train_samples: List[CodeSample],
        val_samples: List[CodeSample]
    ) -> Dict[str, Any]:
        """
        Train the model.
        
        Args:
            train_samples: Training samples
            val_samples: Validation samples
            
        Returns:
            Dict containing training results
        """
        logger.info(f"Starting training: {len(train_samples)} train, {len(val_samples)} val samples")
        
        # Create dataloaders
        train_loader, val_loader = create_dataloaders(
            train_samples,
            val_samples,
            self.tokenizer,
            batch_size=self.config.batch_size,
            eval_batch_size=self.config.eval_batch_size,
            max_length=self.config.max_length
        )
        
        # Initialize optimizer and scheduler
        self._setup_optimizer(len(train_loader))
        
        # Training loop
        for epoch in range(self.config.num_epochs):
            logger.info(f"Epoch {epoch + 1}/{self.config.num_epochs}")
            
            # Train
            train_loss = self._train_epoch(train_loader, epoch)
            
            # Evaluate
            val_loss, metrics = self._evaluate(val_loader)
            
            # Update metrics tracker
            self.metrics_tracker.update(epoch, train_loss, val_loss, metrics)
            
            # Log results
            logger.info(
                f"Epoch {epoch + 1}: "
                f"train_loss={train_loss:.4f}, "
                f"val_loss={val_loss:.4f}, "
                f"accuracy={metrics['accuracy']:.4f}, "
                f"f1={metrics['f1']:.4f}"
            )
            
            # Save checkpoint
            if (epoch + 1) % (self.config.save_steps // len(train_loader)) == 0:
                self._save_checkpoint(epoch, metrics)
            
            # Early stopping
            if self.metrics_tracker.should_stop_early(
                patience=self.config.early_stopping_patience,
                threshold=self.config.early_stopping_threshold
            ):
                logger.info("Early stopping triggered")
                break
        
        # Save final model
        self._save_model()
        
        # Return results
        best_metrics = self.metrics_tracker.get_best_metrics()
        logger.info(f"Training complete. Best F1: {best_metrics.get('f1', 0):.4f}")
        
        return {
            "best_metrics": best_metrics,
            "history": self.metrics_tracker.history
        }
    
    def _train_epoch(
        self,
        train_loader: torch.utils.data.DataLoader,
        epoch: int
    ) -> float:
        """Train for one epoch."""
        self.model.train()
        total_loss = 0.0
        
        progress_bar = tqdm(train_loader, desc=f"Training Epoch {epoch + 1}")
        
        for step, batch in enumerate(progress_bar):
            # Move batch to device
            input_ids = batch["input_ids"].to(self.device)
            attention_mask = batch["attention_mask"].to(self.device)
            labels = batch["labels"].to(self.device)
            
            # Forward pass
            outputs = self.model(input_ids, attention_mask, labels)
            loss = outputs["loss"]
            
            # Backward pass
            loss.backward()
            
            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(
                self.model.parameters(),
                self.config.max_grad_norm
            )
            
            # Optimizer step
            if (step + 1) % self.config.gradient_accumulation_steps == 0:
                self.optimizer.step()
                self.scheduler.step()
                self.optimizer.zero_grad()
            
            total_loss += loss.item()
            progress_bar.set_postfix({"loss": loss.item()})
        
        avg_loss = total_loss / len(train_loader)
        return avg_loss
    
    def _evaluate(
        self,
        val_loader: torch.utils.data.DataLoader
    ) -> tuple[float, Dict[str, float]]:
        """Evaluate the model."""
        self.model.eval()
        total_loss = 0.0
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            for batch in tqdm(val_loader, desc="Evaluating"):
                input_ids = batch["input_ids"].to(self.device)
                attention_mask = batch["attention_mask"].to(self.device)
                labels = batch["labels"].to(self.device)
                
                outputs = self.model(input_ids, attention_mask, labels)
                loss = outputs["loss"]
                
                total_loss += loss.item()
                
                predictions = torch.argmax(outputs["logits"], dim=-1)
                all_predictions.extend(predictions.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        avg_loss = total_loss / len(val_loader)
        metrics = self.metrics_calculator.calculate_metrics(all_predictions, all_labels)
        
        return avg_loss, metrics
    
    def _setup_optimizer(self, num_training_steps_per_epoch: int) -> None:
        """Setup optimizer and scheduler."""
        total_steps = num_training_steps_per_epoch * self.config.num_epochs
        
        self.optimizer = AdamW(
            self.model.parameters(),
            lr=self.config.learning_rate,
            weight_decay=self.config.weight_decay
        )
        
        self.scheduler = get_linear_schedule_with_warmup(
            self.optimizer,
            num_warmup_steps=self.config.warmup_steps,
            num_training_steps=total_steps
        )
        
        logger.info(f"Optimizer configured: lr={self.config.learning_rate}, total_steps={total_steps}")
    
    def _save_checkpoint(self, epoch: int, metrics: Dict[str, float]) -> None:
        """Save training checkpoint."""
        output_dir = Path(self.config.output_dir) / f"checkpoint-epoch-{epoch + 1}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        checkpoint = {
            "epoch": epoch,
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "scheduler_state_dict": self.scheduler.state_dict(),
            "metrics": metrics,
            "config": self.config.model_dump()
        }
        
        torch.save(checkpoint, output_dir / "checkpoint.pt")
        logger.info(f"Checkpoint saved to {output_dir}")
    
    def _save_model(self) -> None:
        """Save final trained model."""
        output_dir = Path(self.config.output_dir) / "final_model"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save model
        torch.save(self.model.state_dict(), output_dir / "model.pt")
        
        # Save tokenizer
        self.tokenizer.save(str(output_dir))
        
        # Save config
        with open(output_dir / "config.json", "w") as f:
            f.write(self.config.model_dump_json(indent=2))
        
        logger.info(f"Model saved to {output_dir}")
    
    def load_checkpoint(self, checkpoint_path: str) -> None:
        """
        Load model from checkpoint.
        
        Args:
            checkpoint_path: Path to checkpoint file
        """
        checkpoint = torch.load(checkpoint_path, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])
        logger.info(f"Model loaded from {checkpoint_path}")
