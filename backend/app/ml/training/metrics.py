"""
Evaluation metrics for vulnerability detection.
"""

from typing import Dict, List
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from app.core.logging import logger


class MetricsCalculator:
    """Calculator for evaluation metrics."""
    
    @staticmethod
    def calculate_metrics(
        predictions: List[int],
        labels: List[int]
    ) -> Dict[str, float]:
        """
        Calculate all evaluation metrics.
        
        Args:
            predictions: Predicted labels
            labels: True labels
            
        Returns:
            Dict containing all metrics
        """
        accuracy = accuracy_score(labels, predictions)
        precision = precision_score(labels, predictions, zero_division=0)
        recall = recall_score(labels, predictions, zero_division=0)
        f1 = f1_score(labels, predictions, zero_division=0)
        
        metrics = {
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1)
        }
        
        logger.info(f"Metrics: Acc={accuracy:.4f}, P={precision:.4f}, R={recall:.4f}, F1={f1:.4f}")
        
        return metrics
    
    @staticmethod
    def calculate_confusion_matrix(
        predictions: List[int],
        labels: List[int]
    ) -> np.ndarray:
        """
        Calculate confusion matrix.
        
        Args:
            predictions: Predicted labels
            labels: True labels
            
        Returns:
            np.ndarray: Confusion matrix
        """
        return confusion_matrix(labels, predictions)
    
    @staticmethod
    def get_classification_report(
        predictions: List[int],
        labels: List[int],
        target_names: List[str] = None
    ) -> str:
        """
        Get detailed classification report.
        
        Args:
            predictions: Predicted labels
            labels: True labels
            target_names: Names for target classes
            
        Returns:
            str: Classification report
        """
        if target_names is None:
            target_names = ["Safe", "Vulnerable"]
        
        return classification_report(
            labels,
            predictions,
            target_names=target_names,
            zero_division=0
        )
    
    @staticmethod
    def calculate_per_class_metrics(
        predictions: List[int],
        labels: List[int]
    ) -> Dict[str, Dict[str, float]]:
        """
        Calculate metrics per class.
        
        Args:
            predictions: Predicted labels
            labels: True labels
            
        Returns:
            Dict containing per-class metrics
        """
        cm = confusion_matrix(labels, predictions)
        
        # For binary classification
        tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)
        
        safe_metrics = {
            "precision": tn / (tn + fn) if (tn + fn) > 0 else 0.0,
            "recall": tn / (tn + fp) if (tn + fp) > 0 else 0.0,
            "support": int(tn + fp)
        }
        
        vulnerable_metrics = {
            "precision": tp / (tp + fp) if (tp + fp) > 0 else 0.0,
            "recall": tp / (tp + fn) if (tp + fn) > 0 else 0.0,
            "support": int(tp + fn)
        }
        
        return {
            "safe": safe_metrics,
            "vulnerable": vulnerable_metrics
        }


class MetricsTracker:
    """Tracker for training metrics over time."""
    
    def __init__(self):
        """Initialize metrics tracker."""
        self.history = {
            "train_loss": [],
            "val_loss": [],
            "accuracy": [],
            "precision": [],
            "recall": [],
            "f1": []
        }
        self.best_f1 = 0.0
        self.best_epoch = 0
    
    def update(
        self,
        epoch: int,
        train_loss: float,
        val_loss: float,
        metrics: Dict[str, float]
    ) -> None:
        """
        Update metrics for current epoch.
        
        Args:
            epoch: Current epoch
            train_loss: Training loss
            val_loss: Validation loss
            metrics: Evaluation metrics
        """
        self.history["train_loss"].append(train_loss)
        self.history["val_loss"].append(val_loss)
        self.history["accuracy"].append(metrics["accuracy"])
        self.history["precision"].append(metrics["precision"])
        self.history["recall"].append(metrics["recall"])
        self.history["f1"].append(metrics["f1"])
        
        if metrics["f1"] > self.best_f1:
            self.best_f1 = metrics["f1"]
            self.best_epoch = epoch
            logger.info(f"New best F1 score: {self.best_f1:.4f} at epoch {epoch}")
    
    def get_best_metrics(self) -> Dict[str, float]:
        """Get best metrics achieved."""
        if not self.history["f1"]:
            return {}
        
        best_idx = self.best_epoch
        return {
            "epoch": best_idx,
            "train_loss": self.history["train_loss"][best_idx],
            "val_loss": self.history["val_loss"][best_idx],
            "accuracy": self.history["accuracy"][best_idx],
            "precision": self.history["precision"][best_idx],
            "recall": self.history["recall"][best_idx],
            "f1": self.best_f1
        }
    
    def should_stop_early(self, patience: int = 3, threshold: float = 0.001) -> bool:
        """
        Check if training should stop early.
        
        Args:
            patience: Number of epochs to wait
            threshold: Minimum improvement threshold
            
        Returns:
            bool: True if should stop
        """
        if len(self.history["f1"]) < patience + 1:
            return False
        
        recent_f1 = self.history["f1"][-patience:]
        best_recent = max(recent_f1)
        
        if self.best_f1 - best_recent > threshold:
            logger.info(f"Early stopping triggered: no improvement for {patience} epochs")
            return True
        
        return False
