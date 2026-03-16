"""
Test Hybrid Detection Mode

Run this to test the hybrid detector with various code samples.
"""

from app.scanner.hybrid_detector import HybridDetector, DetectionMode
from app.core.logging import logger


def test_hybrid_detection():
    """Test hybrid detection with sample code"""
    
    print("=" * 80)
    print("HYBRID DETECTION MODE TEST")
    print("=" * 80)
    
    # Initialize detector
    print("\n1. Initializing Hybrid Detector...")
    detector = HybridDetector(
        model_path=None,  # Will use AST-only if no model
        device="cpu",
        mode=DetectionMode.HYBRID
    )
    
    info = detector.get_info()
    print(f"   Mode: {info['mode']}")
    print(f"   ML Available: {info['ml_available']}")
    print(f"   AST Enabled: {info['ast_enabled']}")
    
    # Test cases
    test_cases = [
        {
            "name": "Buffer Overflow (C)",
            "code": "strcpy(buffer, user_input);",
            "language": "c",
            "expected": True
        },
        {
            "name": "Command Injection (Python)",
            "code": "os.system('ping ' + user_input)",
            "language": "python",
            "expected": True
        },
        {
            "name": "XSS (JavaScript)",
            "code": "document.getElementById('output').innerHTML = userInput;",
            "language": "javascript",
            "expected": True
        },
        {
            "name": "SQL Injection (Python)",
            "code": "cursor.execute('SELECT * FROM users WHERE id = ' + user_id)",
            "language": "python",
            "expected": True
        },
        {
            "name": "Safe Code (Python)",
            "code": "result = calculate_sum(a, b)\nprint(result)",
            "language": "python",
            "expected": False
        }
    ]
    
    print("\n2. Running Test Cases...")
    print("-" * 80)
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test['name']}")
        print(f"Code: {test['code'][:60]}...")
        
        try:
            result = detector.detect(
                code=test['code'],
                language=test['language']
            )
            
            print(f"   Vulnerable: {result.is_vulnerable}")
            print(f"   Confidence: {result.confidence:.2%}")
            print(f"   Type: {result.vulnerability_type}")
            print(f"   Severity: {result.severity}")
            print(f"   Method: {result.detection_method}")
            print(f"   AST Findings: {len(result.ast_findings)}")
            print(f"   Processing Time: {result.processing_time_ms:.2f}ms")
            
            # Check if result matches expected
            if result.is_vulnerable == test['expected']:
                print(f"   ✅ PASS")
                passed += 1
            else:
                print(f"   ❌ FAIL (Expected: {test['expected']})")
                failed += 1
        
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            failed += 1
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total Tests: {len(test_cases)}")
    print(f"Passed: {passed} ✅")
    print(f"Failed: {failed} ❌")
    print(f"Success Rate: {passed/len(test_cases)*100:.1f}%")
    print("=" * 80)
    
    # Mode switching test
    print("\n3. Testing Mode Switching...")
    print("-" * 80)
    
    modes = [DetectionMode.AST_ONLY, DetectionMode.HYBRID]
    
    for mode in modes:
        detector.set_mode(mode)
        print(f"\nMode: {mode.value}")
        
        result = detector.detect(
            code="eval(user_input)",
            language="python"
        )
        
        print(f"   Detection Method: {result.detection_method}")
        print(f"   Vulnerable: {result.is_vulnerable}")
        print(f"   Confidence: {result.confidence:.2%}")
    
    print("\n" + "=" * 80)
    print("HYBRID DETECTION TEST COMPLETE!")
    print("=" * 80)


if __name__ == "__main__":
    test_hybrid_detection()
