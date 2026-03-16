"""
Test script for Phase 3 - ML components.
Run this to verify ML infrastructure without full training.
"""

from pathlib import Path
from app.ml import ModelConfig, VulnerabilityClassifier, CodeTokenizer


def test_phase3():
    """Test Phase 3 ML components."""
    print("=" * 60)
    print("Phase 3 - Model Training Pipeline Test")
    print("=" * 60)
    print()
    
    # Test configuration
    print("[1/4] Testing configuration...")
    try:
        config = ModelConfig(
            model_name="microsoft/codebert-base",
            num_epochs=2,
            batch_size=4,
            device="cpu"
        )
        print("✓ Configuration created")
        print(f"  - Model: {config.model_name}")
        print(f"  - Epochs: {config.num_epochs}")
        print(f"  - Batch size: {config.batch_size}")
    except Exception as e:
        print(f"✗ Configuration failed: {e}")
        return
    print()
    
    # Test tokenizer
    print("[2/4] Testing tokenizer...")
    try:
        tokenizer = CodeTokenizer(config)
        
        sample_code = """
        void copy_data(char *dest, char *src) {
            strcpy(dest, src);
        }
        """
        
        encoded = tokenizer.tokenize(sample_code, return_tensors="pt")
        print("✓ Tokenizer loaded and working")
        print(f"  - Vocab size: {tokenizer.get_vocab_size()}")
        print(f"  - Input shape: {encoded['input_ids'].shape}")
    except Exception as e:
        print(f"✗ Tokenizer failed: {e}")
        return
    print()
    
    # Test model
    print("[3/4] Testing model...")
    try:
        model = VulnerabilityClassifier(config)
        params = model.get_num_parameters()
        print("✓ Model initialized")
        print(f"  - Total parameters: {params['total']:,}")
        print(f"  - Trainable parameters: {params['trainable']:,}")
    except Exception as e:
        print(f"✗ Model initialization failed: {e}")
        return
    print()
    
    # Test forward pass
    print("[4/4] Testing forward pass...")
    try:
        import torch
        
        # Create dummy input
        input_ids = encoded['input_ids']
        attention_mask = encoded['attention_mask']
        labels = torch.tensor([1])
        
        # Forward pass
        outputs = model(input_ids, attention_mask, labels)
        
        print("✓ Forward pass successful")
        print(f"  - Loss: {outputs['loss'].item():.4f}")
        print(f"  - Logits shape: {outputs['logits'].shape}")
        
        # Test prediction
        predictions = model.predict(input_ids, attention_mask)
        print(f"  - Prediction: {predictions.item()} ({'Vulnerable' if predictions.item() == 1 else 'Safe'})")
        
    except Exception as e:
        print(f"✗ Forward pass failed: {e}")
        import traceback
        traceback.print_exc()
        return
    print()
    
    print("=" * 60)
    print("Phase 3 Test Complete!")
    print("=" * 60)
    print()
    print("All ML components are working correctly.")
    print("Ready to train model with: python train_model.py")
    print()


if __name__ == "__main__":
    test_phase3()
