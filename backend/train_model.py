"""
Standalone training script for vulnerability detection model.
Run this to train the model on a dataset.
"""

from pathlib import Path
from app.dataset import DatasetService
from app.ml import ModelConfig, VulnerabilityTrainer


def train_model():
    """Train vulnerability detection model."""
    print("=" * 60)
    print("Phase 3 - Model Training Pipeline")
    print("=" * 60)
    print()
    
    # Configuration
    print("[1/6] Configuring training...")
    config = ModelConfig(
        model_name="microsoft/codebert-base",
        num_epochs=3,
        batch_size=8,
        learning_rate=2e-5,
        max_length=512,
        device="cpu",  # Change to "cuda" if GPU available
        output_dir="model_weights"
    )
    print(f"✓ Model: {config.model_name}")
    print(f"✓ Epochs: {config.num_epochs}")
    print(f"✓ Batch size: {config.batch_size}")
    print(f"✓ Device: {config.device}")
    print()
    
    # Load dataset
    print("[2/6] Loading dataset...")
    dataset_service = DatasetService(
        data_dir=Path("data/raw"),
        cache_dir=Path("data/cache")
    )
    
    try:
        loader = dataset_service.load_dataset("bigvul")
        samples = list(loader.load())
        print(f"✓ Loaded {len(samples)} samples")
    except Exception as e:
        print(f"✗ Error loading dataset: {e}")
        return
    print()
    
    # Preprocess
    print("[3/6] Preprocessing data...")
    try:
        samples = dataset_service.preprocess_samples(
            samples,
            clean=True,
            validate=True
        )
        print(f"✓ Preprocessed {len(samples)} samples")
    except Exception as e:
        print(f"✗ Error preprocessing: {e}")
        return
    print()
    
    # Split data
    print("[4/6] Splitting data...")
    train_split = 0.8
    split_idx = int(len(samples) * train_split)
    train_samples = samples[:split_idx]
    val_samples = samples[split_idx:]
    print(f"✓ Training samples: {len(train_samples)}")
    print(f"✓ Validation samples: {len(val_samples)}")
    print()
    
    # Initialize trainer
    print("[5/6] Initializing trainer...")
    try:
        trainer = VulnerabilityTrainer(config)
        print("✓ Trainer initialized")
    except Exception as e:
        print(f"✗ Error initializing trainer: {e}")
        return
    print()
    
    # Train
    print("[6/6] Training model...")
    print("This may take several minutes...")
    print()
    
    try:
        results = trainer.train(train_samples, val_samples)
        
        print()
        print("=" * 60)
        print("Training Complete!")
        print("=" * 60)
        print()
        print("Best Metrics:")
        best = results["best_metrics"]
        print(f"  Epoch: {best.get('epoch', 0)}")
        print(f"  Accuracy: {best.get('accuracy', 0):.4f}")
        print(f"  Precision: {best.get('precision', 0):.4f}")
        print(f"  Recall: {best.get('recall', 0):.4f}")
        print(f"  F1 Score: {best.get('f1', 0):.4f}")
        print()
        print(f"Model saved to: {config.output_dir}/final_model")
        print()
        
    except Exception as e:
        print(f"✗ Training failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    train_model()
