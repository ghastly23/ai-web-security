"""
Model inference engine for vulnerability detection.
"""

from pathlib import Path
from typing import Optional, Tuple
import torch
import json

from app.core.logging import logger
from app.ml.config import ModelConfig
from app.ml.models import VulnerabilityClassifier
from app.ml.tokenization import CodeTokenizer


class InferenceEngine:
    """Inference engine for vulnerability detection."""
    
    def __init__(self, model_path: str, device: str = "cpu"):
        """
        Initialize inference engine.
        
        Args:
            model_path: Path to trained model directory
            device: Device to run inference on (cpu/cuda)
        """
        self.model_path = Path(model_path)
        self.device = torch.device(device)
        self.model = None
        self.tokenizer = None
        self.config = None
        self._is_loaded = False
        
        logger.info(f"Initializing inference engine: {model_path}")
    
    def load_model(self) -> None:
        """Load trained model and tokenizer."""
        if self._is_loaded:
            logger.warning("Model already loaded")
            return
        
        try:
            # Load config
            config_path = self.model_path / "config.json"
            if config_path.exists():
                with open(config_path, "r") as f:
                    config_dict = json.load(f)
                self.config = ModelConfig(**config_dict)
            else:
                logger.warning("Config not found, using defaults")
                self.config = ModelConfig()
            
            # Load tokenizer
            logger.info("Loading tokenizer...")
            self.tokenizer = CodeTokenizer(self.config)
            
            # Load model
            logger.info("Loading model...")
            self.model = VulnerabilityClassifier(self.config).to(self.device)
            
            model_file = self.model_path / "model.pt"
            if model_file.exists():
                state_dict = torch.load(model_file, map_location=self.device)
                self.model.load_state_dict(state_dict)
                self.model.eval()
                logger.info("Model loaded successfully")
            else:
                raise FileNotFoundError(f"Model file not found: {model_file}")
            
            self._is_loaded = True
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def predict(
        self,
        code: str,
        return_probabilities: bool = False
    ) -> Tuple[int, float]:
        """
        Predict vulnerability for code sample.
        
        Args:
            code: Source code
            return_probabilities: Return class probabilities
            
        Returns:
            Tuple of (prediction, confidence)
        """
        if not self._is_loaded:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        # Tokenize
        encoded = self.tokenizer.tokenize(code, return_tensors="pt")
        input_ids = encoded["input_ids"].to(self.device)
        attention_mask = encoded["attention_mask"].to(self.device)
        
        # Predict
        with torch.no_grad():
            if return_probabilities:
                probabilities = self.model.predict_proba(input_ids, attention_mask)
                prediction = torch.argmax(probabilities, dim=-1).item()
                confidence = probabilities[0, prediction].item()
            else:
                outputs = self.model(input_ids, attention_mask)
                logits = outputs["logits"]
                probabilities = torch.softmax(logits, dim=-1)
                prediction = torch.argmax(probabilities, dim=-1).item()
                confidence = probabilities[0, prediction].item()
        
        return prediction, confidence
    
    def predict_batch(
        self,
        codes: list[str]
    ) -> list[Tuple[int, float]]:
        """
        Predict vulnerabilities for batch of code samples.
        
        Args:
            codes: List of source codes
            
        Returns:
            List of (prediction, confidence) tuples
        """
        if not self._is_loaded:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        # Tokenize batch
        encoded = self.tokenizer.tokenize_batch(codes, return_tensors="pt")
        input_ids = encoded["input_ids"].to(self.device)
        attention_mask = encoded["attention_mask"].to(self.device)
        
        # Predict
        with torch.no_grad():
            outputs = self.model(input_ids, attention_mask)
            logits = outputs["logits"]
            probabilities = torch.softmax(logits, dim=-1)
            predictions = torch.argmax(probabilities, dim=-1)
            
            results = []
            for i in range(len(codes)):
                pred = predictions[i].item()
                conf = probabilities[i, pred].item()
                results.append((pred, conf))
        
        return results
    
    def get_model_info(self) -> dict:
        """Get model information."""
        if not self._is_loaded:
            return {
                "is_loaded": False,
                "model_path": str(self.model_path)
            }
        
        params = self.model.get_num_parameters()
        
        return {
            "is_loaded": True,
            "model_path": str(self.model_path),
            "model_name": self.config.model_name,
            "device": str(self.device),
            "parameters": params,
            "max_length": self.config.max_length
        }
    
    def unload_model(self) -> None:
        """Unload model from memory."""
        if self._is_loaded:
            del self.model
            del self.tokenizer
            self.model = None
            self.tokenizer = None
            self._is_loaded = False
            
            if self.device.type == "cuda":
                torch.cuda.empty_cache()
            
            logger.info("Model unloaded")
