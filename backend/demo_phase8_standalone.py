"""
Phase 8 Standalone Demo - Fix Suggestion Engine

Demonstrates fix generation without external dependencies.
"""

import sys
import io
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

sys.path.insert(0, str(Path(__file__).parent))

# Import only fixer module (no external dependencies)
from app.fixer.patterns import FixPatternLibrary
from app.fixer.generator import FixGenerator
from app.fixer.validator import FixValidator
from app.fixer.engine import FixEngine


def demo_fix_patterns():
    """Demo 1: Fix Pattern Library"""
    print("="*70)
    print("Demo 1: Fix Pattern Library")
    print("="*70)
    
    library = FixPatternLibrary()
    
    print("\n✓ Supported Vulnerability Types:")
    for vtype in library.get_supported_types():
        patterns = library.get_patterns(vtype)
        print(f"  • {vtype}: {len(patterns)} pattern(s)")
    
    print("\n✓ Supported Languages:")
    for lang in library.get_supported_languages():
        print(f"  • {lang}")
    
    # Show example pattern
    print("\n✓ Example Pattern (Buffer Overflow in C):")
    patterns = library.get_patterns("buffer_overflow", "c")
    if patterns:
        pattern = patterns[0]
        print(f"  Name: {pattern.pattern_name}")
        print(f"  Description: {pattern.description}")
        print(f"  Confidence: {pattern.confidence * 100:.0f}%")
        print(f"  Explanation: {pattern.explanation}")


def demo_fix_generation():
    """Demo 2: Fix Generation"""
    print("\n" + "="*70)
    print("Demo 2: Fix Generation")
    print("="*70)
    
    generator = FixGenerator()
    
    examples = [
        ("Buffer Overflow", "strcpy(dest, src);", "buffer_overflow", "c"),
        ("Command Injection", "os.system(user_cmd)", "command_injection", "python"),
        ("SQL Injection", "query = 'SELECT * FROM users WHERE id = ' + user_id", "sql_injection", "python"),
    ]
    
    for name, code, vtype, lang in examples:
        print(f"\n✓ {name}:")
        print(f"  Vulnerable: {code}")
        
        fixes = generator.generate_fixes(code, vtype, lang, line_number=1)
        
        if fixes:
            fix = fixes[0]
            print(f"  Fixed: {fix.fixed_code[:60]}...")
            print(f"  Confidence: {fix.confidence * 100:.0f}%")
            print(f"  Pattern: {fix.pattern_used}")
        else:
            print(f"  No pattern-based fix available")


def demo_fix_validation():
    """Demo 3: Fix Validation"""
    print("\n" + "="*70)
    print("Demo 3: Fix Validation")
    print("="*70)
    
    validator = FixValidator()
    
    test_cases = [
        ("Valid Python", "import os\npassword = os.environ.get('DB_PASSWORD')", "python"),
        ("Invalid Python", "def broken(\nprint('missing')", "python"),
        ("C with Warnings", "char *p = malloc(100);\nstrcpy(p, input);", "c"),
    ]
    
    for name, code, lang in test_cases:
        print(f"\n✓ {name}:")
        result = validator.validate(code, lang)
        print(f"  Valid: {result.is_valid}")
        print(f"  Syntax Valid: {result.syntax_valid}")
        print(f"  Quality Score: {result.quality_score:.2f}")
        if result.issues:
            print(f"  Issues: {len(result.issues)}")
        if result.warnings:
            print(f"  Warnings: {len(result.warnings)}")


def demo_complete_workflow():
    """Demo 4: Complete Fix Workflow"""
    print("\n" + "="*70)
    print("Demo 4: Complete Fix Workflow")
    print("="*70)
    
    engine = FixEngine()
    
    # Example: Buffer overflow
    code = "strcpy(buffer, user_input);"
    vtype = "buffer_overflow"
    lang = "c"
    
    print(f"\n📝 Vulnerable Code:")
    print(f"  {code}")
    print(f"  Type: {vtype}")
    print(f"  Language: {lang}")
    
    # Generate and validate fixes
    print(f"\n🔧 Generating Fixes...")
    validated_fixes = engine.generate_and_validate_fixes(
        code=code,
        vulnerability_type=vtype,
        language=lang,
        line_number=42,
        max_fixes=3
    )
    
    if validated_fixes:
        print(f"✓ Generated {len(validated_fixes)} fix option(s)\n")
        
        for i, vf in enumerate(validated_fixes, 1):
            print(f"  Fix Option {i}:")
            print(f"    Description: {vf.fix.description}")
            print(f"    Fix Confidence: {vf.fix.confidence * 100:.0f}%")
            print(f"    Quality Score: {vf.validation.quality_score * 100:.0f}%")
            print(f"    Overall: {vf.overall_confidence * 100:.0f}%")
            print(f"    Recommended: {'✓ Yes' if vf.is_recommended else '✗ No'}")
            print(f"    Fixed Code: {vf.fix.fixed_code}")
            print()
    else:
        print("✗ No fixes generated")
    
    # Get best fix
    print(f"🏆 Best Fix:")
    best = engine.get_best_fix(code, vtype, lang, 42)
    if best:
        print(f"  {best.fix.description}")
        print(f"  Overall Confidence: {best.overall_confidence * 100:.0f}%")
        print(f"  Recommended: {best.is_recommended}")


def demo_statistics():
    """Demo 5: Engine Statistics"""
    print("\n" + "="*70)
    print("Demo 5: Fix Engine Statistics")
    print("="*70)
    
    engine = FixEngine()
    stats = engine.get_fix_statistics()
    
    print(f"\n📊 Overall Statistics:")
    print(f"  Total Vulnerability Types: {stats['total_vulnerability_types']}")
    print(f"  Total Fix Patterns: {stats['total_patterns']}")
    print(f"  Supported Languages: {len(stats['supported_languages'])}")
    
    print(f"\n📈 Patterns by Language:")
    for lang, count in sorted(stats['patterns_by_language'].items()):
        print(f"  {lang}: {count}")
    
    print(f"\n📈 Patterns by Vulnerability Type:")
    for vtype, count in sorted(stats['patterns_by_type'].items()):
        print(f"  {vtype}: {count}")


def main():
    """Run all demos"""
    print("\n" + "="*70)
    print("Phase 8: Automated Fix Suggestion Engine - Demo")
    print("="*70)
    
    try:
        demo_fix_patterns()
        demo_fix_generation()
        demo_fix_validation()
        demo_complete_workflow()
        demo_statistics()
        
        print("\n" + "="*70)
        print("✓ All Demos Complete!")
        print("="*70)
        
        print("\n🎉 Phase 8 Features:")
        print("  ✓ Pattern-based fix generation")
        print("  ✓ Multi-language support (6 languages)")
        print("  ✓ Syntax validation")
        print("  ✓ Quality scoring")
        print("  ✓ Multiple fix options")
        print("  ✓ Confidence-based recommendations")
        
        print("\n📚 Next Steps:")
        print("  1. Run full tests: python test_phase8.py")
        print("  2. Start API server: python main.py")
        print("  3. Test endpoints: http://localhost:8080/api/docs")
        print("  4. Try: POST /api/v1/fixer/generate")
        
        return 0
        
    except Exception as e:
        print(f"\n✗ Demo failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
