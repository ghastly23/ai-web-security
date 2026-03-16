"""
Test script for Phase 2 - Dataset functionality.
Run this to verify dataset loading and preprocessing.
"""

from pathlib import Path
from app.dataset import DatasetService

def test_phase2():
    """Test Phase 2 functionality."""
    print("=" * 60)
    print("Phase 2 - Dataset Ingestion & Preprocessing Test")
    print("=" * 60)
    print()
    
    # Initialize service
    print("[1/5] Initializing DatasetService...")
    service = DatasetService(
        data_dir=Path("data/raw"),
        cache_dir=Path("data/cache")
    )
    print("✓ Service initialized")
    print()
    
    # Test BigVul
    print("[2/5] Loading BigVul dataset...")
    try:
        loader = service.load_dataset("bigvul")
        samples = list(loader.load())
        print(f"✓ Loaded {len(samples)} samples from BigVul")
        
        if samples:
            sample = samples[0]
            print(f"  - Sample ID: {sample.id}")
            print(f"  - Language: {sample.language}")
            print(f"  - Vulnerable: {sample.is_vulnerable}")
            print(f"  - Type: {sample.vulnerability_type}")
    except Exception as e:
        print(f"✗ Error loading BigVul: {e}")
    print()
    
    # Test Devign
    print("[3/5] Loading Devign dataset...")
    try:
        loader = service.load_dataset("devign")
        samples = list(loader.load())
        print(f"✓ Loaded {len(samples)} samples from Devign")
    except Exception as e:
        print(f"✗ Error loading Devign: {e}")
    print()
    
    # Test preprocessing
    print("[4/5] Testing preprocessing...")
    try:
        loader = service.load_dataset("bigvul")
        samples = list(loader.load())
        processed = service.preprocess_samples(samples, clean=True, validate=True)
        print(f"✓ Preprocessed {len(processed)} samples")
    except Exception as e:
        print(f"✗ Error preprocessing: {e}")
    print()
    
    # Test statistics
    print("[5/5] Calculating statistics...")
    try:
        loader = service.load_dataset("bigvul")
        samples = list(loader.load())
        stats = service.calculate_statistics(samples)
        print(f"✓ Statistics calculated")
        print(f"  - Total samples: {stats.total_samples}")
        print(f"  - Vulnerable: {stats.vulnerable_count}")
        print(f"  - Safe: {stats.safe_count}")
        print(f"  - Languages: {stats.language_distribution}")
        print(f"  - Avg code length: {stats.avg_code_length:.1f}")
    except Exception as e:
        print(f"✗ Error calculating stats: {e}")
    print()
    
    print("=" * 60)
    print("Phase 2 Test Complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_phase2()
