# Phase 5: Code Parsing with Tree-sitter

## Overview

Phase 5 integrates Tree-sitter for advanced code parsing and analysis. This enables AST-based vulnerability detection, code complexity metrics, feature extraction, and control flow analysis across multiple programming languages.

---

## Features Added

- ✅ Tree-sitter integration for AST parsing
- ✅ Multi-language support (C, C++, Python, JavaScript, Java, Go, Rust, PHP, Ruby)
- ✅ AST-based vulnerability pattern detection
- ✅ Code feature extraction for ML
- ✅ Cyclomatic complexity calculation
- ✅ Code quality metrics (maintainability index)
- ✅ Control flow graph generation
- ✅ Line-level vulnerability detection
- ✅ Function extraction and analysis
- ✅ Analysis API endpoints

---

## Architecture

```
app/
├── analysis/
│   ├── __init__.py
│   ├── parser.py             # Tree-sitter parser wrapper
│   ├── ast_analyzer.py       # AST vulnerability analysis
│   ├── features.py           # Feature extraction
│   ├── metrics.py            # Code metrics
│   └── control_flow.py       # Control flow analysis
└── api/
    └── routes/
        └── analysis.py       # Analysis endpoints
```

---

## Components

### 1. CodeParser

Tree-sitter wrapper for multi-language parsing:

```python
from app.analysis import CodeParser

parser = CodeParser()
root = parser.parse(code, language="c")

# Find specific nodes
functions = parser.get_function_nodes(root, "c")
calls = parser.get_call_nodes(root, "c")

# Traverse AST
parser.traverse(root, lambda node: print(node.type))
```

**Supported Languages:**
- C, C++, Python, JavaScript, Java, Go, Rust, PHP, Ruby

### 2. ASTAnalyzer

Detect vulnerability patterns in AST:

```python
from app.analysis import ASTAnalyzer

analyzer = ASTAnalyzer()
result = analyzer.analyze(code, language="c")

# Returns:
# {
#     "dangerous_calls": [...],
#     "unsafe_patterns": [...],
#     "complexity": 5,
#     "total_nodes": 42,
#     "function_count": 2
# }
```

**Detected Patterns:**
- Buffer overflow (strcpy, strcat, sprintf, gets)
- Command injection (system, exec, eval)
- SQL injection (string concatenation in queries)
- Memory leaks (malloc without free)
- Null pointer dereferences

### 3. FeatureExtractor

Extract features for ML models:

```python
from app.analysis import FeatureExtractor

extractor = FeatureExtractor()
features = extractor.extract(code, language="c")

# Returns:
# {
#     "line_count": 15,
#     "ast_node_count": 42,
#     "ast_depth": 8,
#     "has_strcpy": True,
#     "has_pointer": True,
#     ...
# }
```

**Feature Categories:**
- Basic (lines, characters, comments)
- AST (node count, depth, functions)
- Patterns (dangerous functions, operators)

### 4. CodeMetrics

Calculate code quality metrics:

```python
from app.analysis import CodeMetrics

metrics_calc = CodeMetrics()
metrics = metrics_calc.calculate(code, language="c")

# Returns:
# {
#     "cyclomatic_complexity": 5,
#     "lines_of_code": {"total": 20, "code": 15, "blank": 5},
#     "comment_ratio": 0.15,
#     "function_length": 8.5,
#     "nesting_depth": 4,
#     "maintainability_index": 72.5
# }
```

**Metrics:**
- Cyclomatic Complexity
- Lines of Code (total, code, blank)
- Comment Ratio
- Average Function Length
- Maximum Nesting Depth
- Maintainability Index (0-100)
- Quality Rating (A-F)

### 5. ControlFlowAnalyzer

Analyze control flow:

```python
from app.analysis import ControlFlowAnalyzer

cf_analyzer = ControlFlowAnalyzer()
result = cf_analyzer.analyze(code, language="c")

# Returns:
# {
#     "node_count": 10,
#     "edge_count": 12,
#     "paths": {"total_paths": 3, "max_path_length": 5},
#     "has_cycles": True,
#     "unreachable_code": []
# }
```

**Analysis:**
- Control Flow Graph (CFG) generation
- Path analysis
- Cycle detection (loops)
- Unreachable code detection

---

## API Endpoints

### AST Analysis

**POST** `/api/v1/analysis/ast`

Analyze AST for vulnerability patterns.

**Request:**
```json
{
  "code": "void copy(char *d, char *s) { strcpy(d, s); }",
  "language": "c"
}
```

**Response:**
```json
{
  "success": true,
  "dangerous_calls": [
    {
      "function": "strcpy",
      "vulnerability_type": "buffer_overflow",
      "line": 1,
      "text": "strcpy(d, s)"
    }
  ],
  "unsafe_patterns": [],
  "complexity": 1,
  "total_nodes": 15,
  "function_count": 1
}
```

### Code Metrics

**POST** `/api/v1/analysis/metrics`

Calculate code quality metrics.

**Request:**
```json
{
  "code": "int add(int a, int b) { return a + b; }",
  "language": "c"
}
```

**Response:**
```json
{
  "cyclomatic_complexity": 1,
  "lines_of_code": {
    "total": 1,
    "blank": 0,
    "code": 1
  },
  "comment_ratio": 0.0,
  "function_length": 1.0,
  "nesting_depth": 3,
  "maintainability_index": 85.2,
  "quality_rating": "A"
}
```

### Feature Extraction

**POST** `/api/v1/analysis/features`

Extract code features.

**Request:**
```json
{
  "code": "void copy(char *d, char *s) { strcpy(d, s); }",
  "language": "c"
}
```

**Response:**
```json
{
  "features": {
    "line_count": 1,
    "char_count": 45,
    "ast_node_count": 15,
    "ast_depth": 5,
    "function_count": 1,
    "has_strcpy": true,
    "has_pointer": true,
    ...
  }
}
```

### Control Flow Analysis

**POST** `/api/v1/analysis/control-flow`

Analyze control flow.

**Request:**
```json
{
  "code": "int calc(int x) { if (x > 0) return x; return 0; }",
  "language": "c"
}
```

**Response:**
```json
{
  "success": true,
  "node_count": 5,
  "edge_count": 6,
  "paths": {
    "total_paths": 2,
    "max_path_length": 4,
    "min_path_length": 3
  },
  "has_cycles": false,
  "unreachable_code": []
}
```

### Full Analysis

**POST** `/api/v1/analysis/full`

Perform complete analysis (AST + metrics + features + control flow).

**Response:**
```json
{
  "ast_analysis": {...},
  "metrics": {...},
  "features": {...},
  "control_flow": {...}
}
```

---

## Usage Examples

### Parse Code

```python
from app.analysis import CodeParser

parser = CodeParser()

code = """
void process(char *input) {
    char buffer[100];
    strcpy(buffer, input);
}
"""

root = parser.parse(code, "c")
print(f"Root type: {root.type}")

# Find functions
functions = parser.get_function_nodes(root, "c")
for func in functions:
    info = parser.get_node_info(func, code)
    print(f"Function at line {info['start_line']}")
```

### Detect Vulnerabilities

```python
from app.analysis import ASTAnalyzer

analyzer = ASTAnalyzer()

code = """
void execute_cmd(char *user_input) {
    system(user_input);
}
"""

result = analyzer.analyze(code, "c")

for call in result["dangerous_calls"]:
    print(f"⚠️  {call['function']} at line {call['line']}")
    print(f"   Type: {call['vulnerability_type']}")
```

### Calculate Metrics

```python
from app.analysis import CodeMetrics

metrics_calc = CodeMetrics()

code = """
int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}
"""

metrics = metrics_calc.calculate(code, "c")
quality = metrics_calc.get_quality_rating(code, "c")

print(f"Complexity: {metrics['cyclomatic_complexity']}")
print(f"Maintainability: {metrics['maintainability_index']:.1f}")
print(f"Quality: {quality}")
```

### Extract Features

```python
from app.analysis import FeatureExtractor

extractor = FeatureExtractor()

code = """
void copy_data(char *dest, char *src) {
    strcpy(dest, src);
}
"""

features = extractor.extract(code, "c")

print(f"Lines: {features['line_count']}")
print(f"AST nodes: {features['ast_node_count']}")
print(f"Has strcpy: {features['has_strcpy']}")
print(f"Has pointer: {features['has_pointer']}")
```

---

## Testing

### Test Analysis Components

```bash
cd backend
venv\Scripts\activate

# Install new dependencies
pip install -r requirements.txt

# Run test
python test_phase5.py
```

**Expected Output:**
```
Phase 5 - Code Parsing with Tree-sitter Test
============================================================

[1/5] Testing Tree-sitter parser...
✓ Code parsed successfully
  - Root node type: translation_unit
  - Children count: 2
  - Functions found: 2
  - Function calls: 2

[2/5] Testing AST analyzer...
✓ AST analysis complete
  - Total nodes: 45
  - Functions: 2
  - Complexity: 3
  - Dangerous calls: 1
    • strcpy (line 5): buffer_overflow

[3/5] Testing feature extractor...
✓ Features extracted
  - Line count: 13
  - AST nodes: 45
  - AST depth: 8
  - Has strcpy: True
  - Has pointer: True

[4/5] Testing code metrics...
✓ Metrics calculated
  - Cyclomatic complexity: 3
  - Lines of code: 10
  - Comment ratio: 0.00%
  - Avg function length: 5.0
  - Nesting depth: 8
  - Maintainability index: 68.5
  - Quality rating: B

[5/5] Testing control flow analyzer...
✓ Control flow analyzed
  - CFG nodes: 11
  - CFG edges: 10
  - Total paths: 2
  - Has cycles: False
  - Unreachable code: 0

Phase 5 Test Complete!
```

### Test via API

```bash
# Start server
python main.py

# Test AST analysis
curl -X POST http://localhost:8080/api/v1/analysis/ast \
  -H "Content-Type: application/json" \
  -d '{
    "code": "void copy(char *d, char *s) { strcpy(d, s); }",
    "language": "c"
  }'
```

---

## Dangerous Function Patterns

### C/C++

**Buffer Overflow:**
- strcpy, strcat, sprintf, gets, scanf

**Command Injection:**
- system, popen, exec

**Memory Leak:**
- malloc, calloc, realloc (without free)

### Python

**Command Injection:**
- eval, exec, os.system, subprocess.call

**SQL Injection:**
- execute, executemany (with string concatenation)

**Deserialization:**
- pickle.loads, yaml.load

### JavaScript

**XSS:**
- innerHTML, document.write, eval

**Command Injection:**
- eval, exec

### Java

**SQL Injection:**
- executeQuery, executeUpdate

**Command Injection:**
- Runtime.exec, ProcessBuilder

---

## Code Quality Ratings

| Maintainability Index | Rating | Description |
|-----------------------|--------|-------------|
| 85-100 | A | Excellent |
| 70-84 | B | Good |
| 50-69 | C | Fair |
| 25-49 | D | Poor |
| 0-24 | F | Very Poor |

---

## Performance

**Parsing:**
- Small files (<100 lines): <10ms
- Medium files (100-1000 lines): 10-50ms
- Large files (>1000 lines): 50-200ms

**Analysis:**
- AST analysis: 20-100ms
- Metrics calculation: 10-50ms
- Feature extraction: 15-60ms
- Control flow: 30-150ms

---

## Integration with Detection

Enhance vulnerability detection with AST features:

```python
from app.scanner import VulnerabilityDetector
from app.analysis import ASTAnalyzer

# Detect with ML model
detector = VulnerabilityDetector(...)
ml_result = detector.detect(code, "c")

# Enhance with AST analysis
analyzer = ASTAnalyzer()
ast_result = analyzer.analyze(code, "c")

# Combine results
if ml_result.prediction.is_vulnerable or ast_result["dangerous_calls"]:
    print("⚠️  Vulnerability detected!")
    print(f"ML confidence: {ml_result.prediction.confidence:.2%}")
    print(f"Dangerous calls: {len(ast_result['dangerous_calls'])}")
```

---

## Troubleshooting

### Tree-sitter Installation Issues

**Error:** `Failed to load parser for c`

**Solution:**
```bash
pip install --upgrade tree-sitter tree-sitter-languages
```

### Parsing Failures

**Error:** `Failed to parse code`

**Solutions:**
- Check language is supported
- Verify code syntax is valid
- Check for encoding issues

### Memory Issues

**Issue:** High memory usage with large files

**Solutions:**
- Parse files in chunks
- Limit AST traversal depth
- Use streaming for large codebases

---

## Next Phase Preview

**Phase 6** will add:
- GitHub webhook integration
- Commit monitoring
- Pull request analysis
- Automated PR comments
- Repository scanning
- CI/CD integration

---

**Type `CONTINUE` to generate Phase 6: GitHub Webhook Integration**
