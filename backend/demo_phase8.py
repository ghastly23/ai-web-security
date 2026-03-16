"""
Simplified Integration Example - Phase 8

Demonstrates fix generation workflow without requiring all dependencies.
"""

import sys
import io
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

sys.path.insert(0, str(Path(__file__).parent))

from app.fixer import FixEngine
from app.explainer import SecurityExplainer


def demonstrate_fix_workflow():
    """Demonstrate vulnerability detection and fix workflow"""
    
    print("="*70)
    print("AI Security Reviewer - Fix Suggestion Demo")
    print("="*70)
    
    # Sample vulnerable code examples
    examples = [
        {
            "name": "Buffer Overflow (C)",
            "code": "strcpy(dest, src);",
            "type": "buffer_overflow",
            "language": "c",
            "line": 42
        },
        {
            "name": "Command Injection (Python)",
            "code": "os.system(user_input)",
            "type": "command_injection",
            "language": "python",
            "line": 25
        },
        {
            "name": "SQL Injection (Python)",
            "code": "cursor.execute(f'SELECT * FROM users WHERE id = {user_id}')",
            "type": "sql_injection",
            "language": "python",
            "line": 15
        }
    ]
    
    fix_engine = FixEngine()
    explainer = SecurityExplainer()
    
    for i, example in enumerate(examples, 1):
        print(f"\n{'='*70}")
        print(f"Example {i}: {example['name']}")
        print('='*70)
        
        print(f"\n📝 Vulnerable Code (Line {example['line']}):")
        print(f"  {example['code']}")
        
        # Get explanation
        print(f"\n📚 Security Explanation:")
        try:
            explanation = explainer.explain(
                vulnerability_type=example['type'],
                code=example['code'],
                include_cwe=True
            )
            print(f"  CWE: {explanation['cwe']['id']} - {explanation['cwe']['name']}")
            print(f"  Severity: {explanation['severity']['severity'].upper()} ({explanation['severity']['score']}/10)")
            print(f"  Summary: {explanation['summary'][:100]}...")
        except Exception as e:
            print(f"  (Explanation generation skipped: {e})")
        
        # Generate fixes
        print(f"\n🔧 Automated Fix Suggestions:")
        try:
            validated_fixes = fix_engine.generate_and_validate_fixes(
                code=example['code'],
                vulnerability_type=example['type'],
                language=example['language'],
                line_number=example['line'],
                max_fixes=2
            )
            
            if validated_fixes:
                for j, vf in enumerate(validated_fixes, 1):
                    print(f"\n  Option {j}: {vf.fix.description}")
                    print(f"    Confidence: {vf.overall_confidence * 100:.0f}%")
                    print(f"    Recommended: {'✓ Yes' if vf.is_recommended else '✗ No'}")
                    print(f"    Fixed Code: {vf.fix.fixed_code[:80]}...")
                    
                    if vf.validation.warnings:
                        print(f"    Warnings: {len(vf.validation.warnings)}")
            else:
                print("  No automated fixes available")
        except Exception as e:
            print(f"  (Fix generation error: {e})")
    
    # Show statistics
    print(f"\n{'='*70}")
    print("📊 Fix Engine Statistics")
    print('='*70)
    
    stats = fix_engine.get_fix_statistics()
    print(f"\n✓ Total Vulnerability Types: {stats['total_vulnerability_types']}")
    print(f"✓ Total Fix Patterns: {stats['total_patterns']}")
    print(f"✓ Supported Languages: {', '.join(stats['supported_languages'])}")
    
    print(f"\n📈 Patterns by Type:")
    for vtype, count in sorted(stats['patterns_by_type'].items()):
        print(f"  {vtype}: {count} pattern(s)")
    
    print(f"\n{'='*70}")
    print("✓ Demo Complete!")
    print('='*70)
    print("\nKey Features Demonstrated:")
    print("  1. ✓ Vulnerability explanation with CWE mapping")
    print("  2. ✓ Automated fix generation")
    print("  3. ✓ Multiple fix options per vulnerability")
    print("  4. ✓ Fix validation and quality scoring")
    print("  5. ✓ Confidence-based recommendations")
    print("\nTo test the full API:")
    print("  1. Run: python main.py")
    print("  2. Visit: http://localhost:8080/api/docs")
    print("  3. Try: POST /api/v1/fixer/generate")


def main():
    """Run demo"""
    try:
        demonstrate_fix_workflow()
        return 0
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
