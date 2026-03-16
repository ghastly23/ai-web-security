"""
CodeBERT-based vulnerability detection model.
"""

from typing import Dict, Any, Optional
import torch
import torch.nn as nn
from transformers import AutoModel

from app.core.logging import logger
from app.ml.config import ModelConfig


class VulnerabilityClassifier(nn.Module):
    """
    Vulnerability detection classifier using CodeBERT.
    """
    
    def __init__(self, config: ModelConfig):
        """
        Initialize vulnerability classifier.
        
        Args:
            config: Model configuration
        """
        super().__init__()
        self.config = config
        
        logger.info(f"Initializing model: {config.model_name}")
        
        # Load pre-trained CodeBERT
        self.encoder = AutoModel.from_pretrained(
            config.model_name,
            cache_dir=config.cache_dir
        )
        
        # Classification head
        self.dropout = nn.Dropout(config.dropout)
        self.classifier = nn.Linear(config.hidden_size, config.num_labels)
        
        logger.info("Model initialized successfully")
    
    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor,
        labels: Optional[torch.Tensor] = None
    ) -> Dict[str, torch.Tensor]:
        """
        Forward pass.
        
        Args:
            input_ids: Input token IDs [batch_size, seq_len]
            attention_mask: Attention mask [batch_size, seq_len]
            labels: Optional labels [batch_size]
            
        Returns:
            Dict containing loss and logits
        """
        # Encode with CodeBERT
        outputs = self.encoder(
            input_ids=input_ids,
            attention_mask=attention_mask
        )
        
        # Use [CLS] token representation
        pooled_output = outputs.last_hidden_state[:, 0, :]
        
        # Apply dropout and classification
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        
        result = {"logits": logits}
        
        # Calculate loss if labels provided
        if labels is not None:
            loss_fct = nn.CrossEntropyLoss()
            loss = loss_fct(logits, labels)
            result["loss"] = loss
        
        return result
    
    def predict(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor
    ) -> torch.Tensor:
        """
        Make predictions.
        
        Args:
            input_ids: Input token IDs
            attention_mask: Attention mask
            
        Returns:
            torch.Tensor: Predicted class labels
        """
        self.eval()
        with torch.no_grad():
            outputs = self.forward(input_ids, attention_mask)
            predictions = torch.argmax(outputs["logits"], dim=-1)
        return predictions
    
    def predict_proba(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor
    ) -> torch.Tensor:
        """
        Get prediction probabilities.
        
        Args:
            input_ids: Input token IDs
            attention_mask: Attention mask
            
        Returns:
            torch.Tensor: Class probabilities
        """
        self.eval()
        with torch.no_grad():
            outputs = self.forward(input_ids, attention_mask)
            probabilities = torch.softmax(outputs["logits"], dim=-1)
        return probabilities
    
    def freeze_encoder(self) -> None:
        """Freeze encoder parameters for fine-tuning only the classifier."""
        for param in self.encoder.parameters():
            param.requires_grad = False
        logger.info("Encoder frozen")
    
    def unfreeze_encoder(self) -> None:
        """Unfreeze encoder parameters."""
        for param in self.encoder.parameters():
            param.requires_grad = True
        logger.info("Encoder unfrozen")
    
    def get_num_parameters(self) -> Dict[str, int]:
        """Get number of parameters."""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        
        return {
            "total": total,
            "trainable": trainable,
            "frozen": total - trainable
        }
