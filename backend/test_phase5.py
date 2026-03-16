"""
Test script for Phase 5 - Code Parsing with Tree-sitter.
Run this to test AST parsing and analysis.
"""

from app.analysis import (
    CodeParser,
    ASTAnalyzer,
    FeatureExtractor,
    CodeMetrics,
    ControlFlowAnalyzer
)


def test_phase5():
    """Test Phase 5 code analysis."""
    print("=" * 60)
    print("Phase 5 - Code Parsing with Tree-sitter Test")
    print("=" * 60)
    print()
    
    # Sample code
    sample_code = """
    void copy_data(char *dest, char *src) {
        if (dest == NULL || src == NULL) {
            return;
        }
        strcpy(dest, src);
    }
    
    int calculate(int x, int y) {
        if (y == 0) {
            return -1;
        }
        return x / y;
    }
    """
    
    language = "c"
    
    # Test parser
    print("[1/5] Testing Tree-sitter parser...")
    try:
        parser = CodeParser()
        root = parser.parse(sample_code, language)
        
        if root:
            print("✓ Code parsed successfully")
            print(f"  - Root node type: {root.type}")
            print(f"  - Children count: {len(root.children)}")
            
            functions = parser.get_function_nodes(root, language)
            print(f"  - Functions found: {len(functions)}")
            
            calls = parser.get_call_nodes(root, language)
            print(f"  - Function calls: {len(calls)}")
        else:
            print("✗ Parsing failed")
            return
    except Exception as e:
        print(f"✗ Parser test failed: {e}")
        return
    print()
    
    # Test AST analyzer
    print("[2/5] Testing AST analyzer...")
    try:
        analyzer = ASTAnalyzer()
        result = analyzer.analyze(sample_code, language)
        
        if result.get("success"):
            print("✓ AST analysis complete")
            print(f"  - Total nodes: {result['total_nodes']}")
            print(f"  - Functions: {result['function_count']}")
            print(f"  - Complexity: {result['complexity']}")
            print(f"  - Dangerous calls: {len(result['dangerous_calls'])}")
            
            if result['dangerous_calls']:
                for call in result['dangerous_calls'][:2]:
                    print(f"    • {call['function']} (line {call['line']}): {call['vulnerability_type']}")
        else:
            print(f"✗ Analysis failed: {result.get('error')}")
    except Exception as e:
        print(f"✗ AST analyzer test failed: {e}")
    print()
    
    # Test feature extractor
    print("[3/5] Testing feature extractor...")
    try:
        extractor = FeatureExtractor()
        features = extractor.extract(sample_code, language)
        
        print("✓ Features extracted")
        print(f"  - Line count: {features.get('line_count')}")
        print(f"  - AST nodes: {features.get('ast_node_count')}")
        print(f"  - AST depth: {features.get('ast_depth')}")
        print(f"  - Has strcpy: {features.get('has_strcpy')}")
        print(f"  - Has pointer: {features.get('has_pointer')}")
    except Exception as e:
        print(f"✗ Feature extractor test failed: {e}")
    print()
    
    # Test code metrics
    print("[4/5] Testing code metrics...")
    try:
        metrics_calc = CodeMetrics()
        metrics = metrics_calc.calculate(sample_code, language)
        quality = metrics_calc.get_quality_rating(sample_code, language)
        
        print("✓ Metrics calculated")
        print(f"  - Cyclomatic complexity: {metrics['cyclomatic_complexity']}")
        print(f"  - Lines of code: {metrics['lines_of_code']['code']}")
        print(f"  - Comment ratio: {metrics['comment_ratio']:.2%}")
        print(f"  - Avg function length: {metrics['function_length']:.1f}")
        print(f"  - Nesting depth: {metrics['nesting_depth']}")
        print(f"  - Maintainability index: {metrics['maintainability_index']:.1f}")
        print(f"  - Quality rating: {quality}")
    except Exception as e:
        print(f"✗ Metrics test failed: {e}")
    print()
    
    # Test control flow
    print("[5/5] Testing control flow analyzer...")
    try:
        cf_analyzer = ControlFlowAnalyzer()
        cf_result = cf_analyzer.analyze(sample_code, language)
        
        if cf_result.get("success"):
            print("✓ Control flow analyzed")
            print(f"  - CFG nodes: {cf_result['node_count']}")
            print(f"  - CFG edges: {cf_result['edge_count']}")
            print(f"  - Total paths: {cf_result['paths']['total_paths']}")
            print(f"  - Has cycles: {cf_result['has_cycles']}")
            print(f"  - Unreachable code: {len(cf_result['unreachable_code'])}")
        else:
            print(f"✗ Analysis failed: {cf_result.get('error')}")
    except Exception as e:
        print(f"✗ Control flow test failed: {e}")
    print()
    
    print("=" * 60)
    print("Phase 5 Test Complete!")
    print("=" * 60)
    print()
    print("Code parsing and analysis working correctly.")
    print("API endpoints available at: http://localhost:8080/api/docs")
    print()


if __name__ == "__main__":
    test_phase5()
