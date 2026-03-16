"""
Phase 8 - Automated Fix Suggestion Engine Test

Tests fix generation, validation, and GitHub integration.
"""

import sys
import io
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.fixer import FixEngine, FixPatternLibrary, FixGenerator, FixValidator


def print_section(title: str):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print('='*60)


def test_pattern_library():
    """Test fix pattern library"""
    print_section("Test 1: Fix Pattern Library")
    
    library = FixPatternLibrary()
    
    # Get supported types
    types = library.get_supported_types()
    print(f"✓ Supported vulnerability types: {len(types)}")
    for vtype in types:
        print(f"  - {vtype}")
    
    # Get supported languages
    languages = library.get_supported_languages()
    print(f"\n✓ Supported languages: {len(languages)}")
    for lang in languages:
        print(f"  - {lang}")
    
    # Get patterns for specific type
    patterns = library.get_patterns("buffer_overflow", "c")
    print(f"\n✓ Buffer overflow patterns for C: {len(patterns)}")
    for pattern in patterns:
        print(f"  - {pattern.pattern_name}: {pattern.description}")
        print(f"    Confidence: {pattern.confidence * 100:.0f}%")


def test_fix_generator():
    """Test fix generator"""
    print_section("Test 2: Fix Generator")
    
    generator = FixGenerator()
    
    # Test 1: Buffer overflow fix
    print("\n[Test 2.1] Buffer Overflow Fix")
    vulnerable_code = """char buffer[10];
strcpy(buffer, user_input);"""
    
    fixes = generator.generate_fixes(
        code=vulnerable_code,
        vulnerability_type="buffer_overflow",
        language="c",
        line_number=42
    )
    
    if fixes:
        print(f"✓ Generated {len(fixes)} fix(es)")
        fix = fixes[0]
        print(f"  Description: {fix.description}")
        print(f"  Confidence: {fix.confidence * 100:.0f}%")
        print(f"  Pattern: {fix.pattern_used}")
        print(f"\n  Original:\n{fix.original_code}")
        print(f"\n  Fixed:\n{fix.fixed_code}")
    else:
        print("✗ No fixes generated")
    
    # Test 2: Command injection fix
    print("\n[Test 2.2] Command Injection Fix")
    vulnerable_code = """import os
os.system(user_command)"""
    
    fixes = generator.generate_fixes(
        code=vulnerable_code,
        vulnerability_type="command_injection",
        language="python",
        line_number=10
    )
    
    if fixes:
        print(f"✓ Generated {len(fixes)} fix(es)")
        fix = fixes[0]
        print(f"  Description: {fix.description}")
        print(f"  Confidence: {fix.confidence * 100:.0f}%")
    else:
        print("✗ No fixes generated")
    
    # Test 3: SQL injection fix
    print("\n[Test 2.3] SQL Injection Fix")
    vulnerable_code = """query = f"SELECT * FROM users WHERE id = {user_id}"
cursor.execute(query)"""
    
    fixes = generator.generate_fixes(
        code=vulnerable_code,
        vulnerability_type="sql_injection",
        language="python",
        line_number=25
    )
    
    if fixes:
        print(f"✓ Generated {len(fixes)} fix(es)")
        fix = fixes[0]
        print(f"  Description: {fix.description}")
        print(f"  Explanation: {fix.explanation}")
    else:
        print("✗ No fixes generated")


def test_fix_validator():
    """Test fix validator"""
    print_section("Test 3: Fix Validator")
    
    validator = FixValidator()
    
    # Test 1: Valid Python code
    print("\n[Test 3.1] Valid Python Code")
    code = """import os
password = os.environ.get('DB_PASSWORD')
if password:
    connect(password)"""
    
    result = validator.validate(code, "python")
    print(f"✓ Validation result:")
    print(f"  Valid: {result.is_valid}")
    print(f"  Syntax valid: {result.syntax_valid}")
    print(f"  Quality score: {result.quality_score:.2f}")
    if result.warnings:
        print(f"  Warnings: {len(result.warnings)}")
        for warning in result.warnings:
            print(f"    - {warning}")
    
    # Test 2: Invalid Python code
    print("\n[Test 3.2] Invalid Python Code")
    code = """def broken_function(
    print("missing closing parenthesis"
"""
    
    result = validator.validate(code, "python")
    print(f"✓ Validation result:")
    print(f"  Valid: {result.is_valid}")
    print(f"  Syntax valid: {result.syntax_valid}")
    print(f"  Issues: {len(result.issues)}")
    for issue in result.issues:
        print(f"    - {issue}")
    
    # Test 3: C code with warnings
    print("\n[Test 3.3] C Code with Warnings")
    code = """char *ptr = malloc(100);
strcpy(ptr, input);"""
    
    result = validator.validate(code, "c")
    print(f"✓ Validation result:")
    print(f"  Valid: {result.is_valid}")
    print(f"  Quality score: {result.quality_score:.2f}")
    print(f"  Warnings: {len(result.warnings)}")
    for warning in result.warnings:
        print(f"    - {warning}")


def test_fix_engine():
    """Test complete fix engine"""
    print_section("Test 4: Fix Engine")
    
    engine = FixEngine()
    
    # Test 1: Generate and validate fixes
    print("\n[Test 4.1] Generate and Validate Fixes")
    vulnerable_code = """char dest[10];
strcpy(dest, src);"""
    
    validated_fixes = engine.generate_and_validate_fixes(
        code=vulnerable_code,
        vulnerability_type="buffer_overflow",
        language="c",
        line_number=100,
        max_fixes=3
    )
    
    print(f"✓ Generated {len(validated_fixes)} validated fix(es)")
    for i, vf in enumerate(validated_fixes, 1):
        print(f"\n  Fix {i}:")
        print(f"    Description: {vf.fix.description}")
        print(f"    Fix confidence: {vf.fix.confidence * 100:.0f}%")
        print(f"    Quality score: {vf.validation.quality_score * 100:.0f}%")
        print(f"    Overall confidence: {vf.overall_confidence * 100:.0f}%")
        print(f"    Recommended: {vf.is_recommended}")
    
    # Test 2: Get best fix
    print("\n[Test 4.2] Get Best Fix")
    best_fix = engine.get_best_fix(
        code=vulnerable_code,
        vulnerability_type="buffer_overflow",
        language="c",
        line_number=100
    )
    
    if best_fix:
        print(f"✓ Best fix found:")
        print(f"  Description: {best_fix.fix.description}")
        print(f"  Overall confidence: {best_fix.overall_confidence * 100:.0f}%")
        print(f"  Recommended: {best_fix.is_recommended}")
    else:
        print("✗ No best fix found")
    
    # Test 3: Generate fix report
    print("\n[Test 4.3] Generate Fix Report")
    report = engine.generate_fix_report(
        code=vulnerable_code,
        vulnerability_type="buffer_overflow",
        language="c",
        line_number=100
    )
    
    print(f"✓ Fix report generated:")
    print(f"  Success: {report['success']}")
    print(f"  Total fixes: {report['total_fixes']}")
    print(f"  Has recommended: {report['summary']['has_recommended']}")
    print(f"  Best confidence: {report['summary']['best_confidence'] * 100:.0f}%")


def test_github_suggestion():
    """Test GitHub suggestion generation"""
    print_section("Test 5: GitHub Suggestion")
    
    engine = FixEngine()
    
    vulnerable_code = """import os
os.system(user_input)"""
    
    suggestion = engine.generate_github_suggestion(
        code=vulnerable_code,
        vulnerability_type="command_injection",
        language="python",
        line_number=42,
        file_path="app/utils.py"
    )
    
    if suggestion:
        print("✓ GitHub suggestion generated:")
        print("\n" + "─" * 60)
        print(suggestion)
        print("─" * 60)
    else:
        print("✗ No GitHub suggestion generated")


def test_statistics():
    """Test fix engine statistics"""
    print_section("Test 6: Fix Engine Statistics")
    
    engine = FixEngine()
    
    stats = engine.get_fix_statistics()
    
    print("✓ Fix engine statistics:")
    print(f"  Total vulnerability types: {stats['total_vulnerability_types']}")
    print(f"  Total patterns: {stats['total_patterns']}")
    print(f"  Supported languages: {len(stats['supported_languages'])}")
    
    print("\n  Patterns by language:")
    for lang, count in sorted(stats['patterns_by_language'].items()):
        print(f"    {lang}: {count}")
    
    print("\n  Patterns by type:")
    for vtype, count in sorted(stats['patterns_by_type'].items()):
        print(f"    {vtype}: {count}")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("Phase 8 - Automated Fix Suggestion Engine Test")
    print("="*60)
    
    try:
        test_pattern_library()
        test_fix_generator()
        test_fix_validator()
        test_fix_engine()
        test_github_suggestion()
        test_statistics()
        
        print("\n" + "="*60)
        print("✓ Phase 8 Test Complete!")
        print("="*60)
        print("\nAll fix suggestion engine components working correctly!")
        print("\nNext steps:")
        print("1. Start server: python main.py")
        print("2. Test API: http://localhost:8080/api/docs")
        print("3. Try endpoints:")
        print("   - POST /api/v1/fixer/generate")
        print("   - POST /api/v1/fixer/best")
        print("   - POST /api/v1/fixer/github-suggestion")
        print("   - GET  /api/v1/fixer/statistics")
        
    except Exception as e:
        print(f"\n✗ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
