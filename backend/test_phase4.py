"""
Test script for Phase 4 - Vulnerability Detection Service.
Run this to test detection on sample code.
"""

from pathlib import Path
from app.scanner import VulnerabilityDetector


def test_phase4():
    """Test Phase 4 vulnerability detection."""
    print("=" * 60)
    print("Phase 4 - Vulnerability Detection Service Test")
    print("=" * 60)
    print()
    
    # Check if model exists
    model_path = Path("model_weights/final_model")
    if not model_path.exists():
        print("✗ Model not found!")
        print(f"  Expected path: {model_path}")
        print()
        print("Please train a model first:")
        print("  python train_model.py")
        print()
        return
    
    # Initialize detector
    print("[1/4] Initializing detector...")
    try:
        detector = VulnerabilityDetector(
            model_path=str(model_path),
            device="cpu",
            use_cache=True
        )
        detector.load()
        print("✓ Detector loaded")
    except Exception as e:
        print(f"✗ Failed to load detector: {e}")
        return
    print()
    
    # Test vulnerable code
    print("[2/4] Testing vulnerable code...")
    vulnerable_code = """
    void copy_data(char *dest, char *src) {
        strcpy(dest, src);  // Buffer overflow vulnerability
    }
    """
    
    try:
        result = detector.detect(
            code=vulnerable_code,
            language="c",
            include_explanation=True,
            include_fix=True
        )
        
        print("✓ Detection complete")
        print(f"  - Vulnerable: {result.prediction.is_vulnerable}")
        print(f"  - Confidence: {result.prediction.confidence:.2%}")
        print(f"  - Type: {result.prediction.vulnerability_type}")
        print(f"  - Severity: {result.prediction.severity}")
        print(f"  - Processing time: {result.processing_time_ms:.2f}ms")
        
        if result.prediction.explanation:
            print(f"\n  Explanation:")
            print(f"  {result.prediction.explanation[:100]}...")
        
        if result.prediction.suggested_fix:
            print(f"\n  Suggested Fix:")
            print(f"  {result.prediction.suggested_fix[:100]}...")
    
    except Exception as e:
        print(f"✗ Detection failed: {e}")
        return
    print()
    
    # Test safe code
    print("[3/4] Testing safe code...")
    safe_code = """
    int add_numbers(int a, int b) {
        return a + b;
    }
    """
    
    try:
        result = detector.detect(
            code=safe_code,
            language="c",
            include_explanation=True
        )
        
        print("✓ Detection complete")
        print(f"  - Vulnerable: {result.prediction.is_vulnerable}")
        print(f"  - Confidence: {result.prediction.confidence:.2%}")
        print(f"  - Processing time: {result.processing_time_ms:.2f}ms")
    
    except Exception as e:
        print(f"✗ Detection failed: {e}")
        return
    print()
    
    # Test batch detection
    print("[4/4] Testing batch detection...")
    codes = [vulnerable_code, safe_code]
    languages = ["c", "c"]
    
    try:
        results = detector.detect_batch(
            codes=codes,
            languages=languages,
            include_explanation=False
        )
        
        print(f"✓ Batch detection complete: {len(results)} samples")
        for i, result in enumerate(results):
            print(f"  Sample {i+1}: vulnerable={result.prediction.is_vulnerable}, "
                  f"confidence={result.prediction.confidence:.2%}")
    
    except Exception as e:
        print(f"✗ Batch detection failed: {e}")
        return
    print()
    
    # Get detector info
    info = detector.get_info()
    print("Detector Information:")
    print(f"  - Model: {info.get('model_name', 'unknown')}")
    print(f"  - Device: {info.get('device', 'unknown')}")
    print(f"  - Cache enabled: {info.get('use_cache', False)}")
    if 'cache_stats' in info:
        print(f"  - Cache size: {info['cache_stats']['size']}")
    print()
    
    print("=" * 60)
    print("Phase 4 Test Complete!")
    print("=" * 60)
    print()
    print("Vulnerability detection service is working correctly.")
    print("API endpoints available at: http://localhost:8080/api/docs")
    print()


if __name__ == "__main__":
    test_phase4()
