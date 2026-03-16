# Phase 7: Security Explanation Engine

## Overview

Phase 7 implements a comprehensive security explanation engine that provides detailed, context-aware explanations for detected vulnerabilities. The system includes CWE mapping, severity assessment, attack scenarios, and remediation guides.

---

## Features Added

- ✅ CWE (Common Weakness Enumeration) database
- ✅ Comprehensive vulnerability information
- ✅ Severity assessment engine with CVSS-like scoring
- ✅ Attack scenario generator
- ✅ Detailed explanation templates
- ✅ Code examples (vulnerable & secure)
- ✅ Remediation guides with checklists
- ✅ Mitigation timelines
- ✅ Multiple output formats (Markdown, HTML, Text)
- ✅ Explanation API endpoints

---

## Architecture

```
app/
├── explainer/
│   ├── __init__.py
│   ├── engine.py          # Main explanation engine
│   ├── cwe_mapper.py      # CWE database & mapper
│   ├── severity.py        # Severity assessment
│   ├── scenarios.py       # Attack scenario generator
│   └── templates.py       # Explanation templates
└── api/
    └── routes/
        └── explainer.py   # Explanation endpoints
```

---

## Components

### 1. CWEMapper

Comprehensive CWE database with detailed information:

```python
from app.explainer import CWEMapper

mapper = CWEMapper()

# Get CWE information
cwe_info = mapper.get_cwe_info("CWE-78")
print(f"Name: {cwe_info.name}")
print(f"Severity: {cwe_info.severity}")
print(f"Impact: {cwe_info.impact}")
print(f"Detection methods: {cwe_info.detection_methods}")
print(f"Consequences: {cwe_info.common_consequences}")
```

**Supported CWEs:**
- CWE-78: OS Command Injection
- CWE-89: SQL Injection
- CWE-120: Buffer Overflow
- CWE-79: Cross-Site Scripting (XSS)
- CWE-22: Path Traversal
- CWE-401: Memory Leak
- CWE-476: NULL Pointer Dereference
- CWE-798: Hardcoded Credentials
- CWE-502: Insecure Deserialization
- CWE-362: Race Condition

**CWE Information Includes:**
- Official name and description
- Severity and likelihood
- Impact assessment
- Detection methods
- Common consequences
- Affected resources
- Official references

### 2. SeverityAssessor

CVSS-like severity assessment:

```python
from app.explainer import SeverityAssessor

assessor = SeverityAssessor()

# Assess vulnerability
assessment = assessor.assess(
    vulnerability_type="command_injection",
    context={
        "confidence": 0.95,
        "publicly_accessible": True,
        "uses_user_input": True
    }
)

print(f"Severity: {assessment['severity']}")  # critical
print(f"Score: {assessment['score']}")        # 9.5/10
print(f"Risk: {assessment['risk_level']}")    # Critical - Immediate action required
```

**Scoring Factors:**
- Base vulnerability score
- Detection confidence
- Code location (production vs test)
- Public accessibility
- Authentication requirements
- User input usage

**Severity Levels:**
- **Critical** (9.0-10.0): Immediate action required
- **High** (7.0-8.9): Should be fixed soon
- **Medium** (4.0-6.9): Should be addressed
- **Low** (2.0-3.9): Consider fixing
- **Info** (0.0-1.9): No immediate action needed

### 3. ScenarioGenerator

Generate realistic attack scenarios:

```python
from app.explainer import ScenarioGenerator

generator = ScenarioGenerator()

# Generate attack scenario
scenario = generator.generate("sql_injection")

print(f"Title: {scenario['title']}")
print("Attack Steps:")
for step in scenario['steps']:
    print(f"  - {step}")

print(f"\nReal-world example: {scenario['real_world_example']}")
```

**Scenario Components:**
- Attack title
- Step-by-step attack process
- Prerequisites for exploitation
- Potential impact
- Real-world examples
- Mitigation timeline

### 4. ExplanationTemplates

Detailed explanation templates:

```python
from app.explainer import ExplanationTemplates

templates = ExplanationTemplates()

# Get template
template = templates.get_template("buffer_overflow")

print(f"Summary: {template['summary']}")
print(f"Technical details: {template['technical_details']}")
print(f"Why dangerous: {template['why_dangerous']}")
print(f"How to fix: {template['how_to_fix']}")
```

**Template Contents:**
- Summary
- Technical details
- Why it's dangerous
- How to fix (step-by-step)
- Vulnerable code example
- Secure code example
- Prevention checklist

### 5. SecurityExplainer

Main explanation engine:

```python
from app.explainer import SecurityExplainer

explainer = SecurityExplainer()

# Generate comprehensive explanation
explanation = explainer.explain(
    vulnerability_type="command_injection",
    code="system(user_input);",
    context={
        "file_path": "app.c",
        "line_number": 42,
        "confidence": 0.95
    },
    include_scenarios=True,
    include_cwe=True
)

# Access explanation components
print(f"Severity: {explanation['severity']['severity']}")
print(f"CWE: {explanation['cwe']['id']}")
print(f"Attack scenario: {explanation['attack_scenario']['title']}")
print(f"Remediation steps: {len(explanation['remediation']['steps'])}")
```

---

## API Endpoints

### Get Vulnerability Explanation

**POST** `/api/v1/explainer/explain`

Get comprehensive vulnerability explanation.

**Request:**
```json
{
  "vulnerability_type": "buffer_overflow",
  "code": "strcpy(dest, src);",
  "file_path": "utils.c",
  "line_number": 42,
  "confidence": 0.95,
  "include_scenarios": true,
  "include_cwe": true
}
```

**Response:**
```json
{
  "vulnerability_type": "buffer_overflow",
  "severity": {
    "severity": "high",
    "score": 8.5,
    "base_score": 8.5,
    "risk_level": "High - Should be fixed soon",
    "metrics": {
      "attack_vector": "network",
      "attack_complexity": "low",
      "confidentiality_impact": "high",
      "integrity_impact": "high",
      "availability_impact": "high"
    }
  },
  "summary": "A buffer overflow occurs when data written to a buffer exceeds its allocated size...",
  "technical_details": "This vulnerability arises from using unsafe functions...",
  "why_dangerous": "Buffer overflows are extremely dangerous because...",
  "remediation": {
    "steps": [
      "Replace unsafe functions with safe alternatives",
      "Always validate input length before copying",
      ...
    ],
    "checklist": [
      "Use safe string functions",
      "Validate all input lengths",
      ...
    ]
  },
  "cwe": {
    "id": "CWE-120",
    "name": "Buffer Overflow",
    "description": "The program copies an input buffer...",
    "detection_methods": ["Static analysis", "Fuzzing", ...],
    "consequences": ["Code execution", "Denial of service", ...],
    "references": ["https://cwe.mitre.org/data/definitions/120.html"]
  },
  "attack_scenario": {
    "title": "Buffer Overflow Attack",
    "steps": [
      "Attacker identifies input field that copies data to fixed-size buffer",
      "Attacker crafts input larger than buffer size",
      ...
    ],
    "prerequisites": [...],
    "impact": [...],
    "real_world_example": "The Morris Worm (1988) exploited..."
  },
  "examples": {
    "vulnerable": "void copy_data(char *dest, char *src) { strcpy(dest, src); }",
    "secure": "void copy_data(char *dest, char *src, size_t dest_size) { ... }"
  },
  "location": {
    "file": "utils.c",
    "line": 42
  }
}
```

### Generate Formatted Report

**POST** `/api/v1/explainer/report`

Generate formatted vulnerability report.

**Request:**
```json
{
  "vulnerability_type": "sql_injection",
  "format": "markdown"
}
```

**Response:**
```json
{
  "vulnerability_type": "sql_injection",
  "format": "markdown",
  "report": "# SQL Injection\n\n**Severity:** CRITICAL (Score: 9.0/10)..."
}
```

### Get CWE Information

**GET** `/api/v1/explainer/cwe/{cwe_id}`

Get detailed CWE information.

**Example:** `/api/v1/explainer/cwe/CWE-78`

**Response:**
```json
{
  "cwe_id": "CWE-78",
  "name": "OS Command Injection",
  "description": "The software constructs all or part of an OS command...",
  "severity": "critical",
  "likelihood": "high",
  "impact": "complete system compromise",
  "detection_methods": ["Static analysis", "Dynamic testing", ...],
  "common_consequences": ["Arbitrary code execution", "Data theft", ...],
  "affected_resources": ["System", "Files", "Processes", ...],
  "references": ["https://cwe.mitre.org/data/definitions/78.html", ...]
}
```

### List All CWEs

**GET** `/api/v1/explainer/cwe?severity=critical`

List all supported CWEs, optionally filtered by severity.

**Response:**
```json
{
  "total": 3,
  "cwes": [
    {
      "cwe_id": "CWE-78",
      "name": "OS Command Injection",
      "severity": "critical"
    },
    {
      "cwe_id": "CWE-89",
      "name": "SQL Injection",
      "severity": "critical"
    },
    ...
  ]
}
```

### List Vulnerability Types

**GET** `/api/v1/explainer/vulnerability-types`

List all supported vulnerability types.

**Response:**
```json
{
  "total": 10,
  "types": [
    {
      "type": "buffer_overflow",
      "name": "Buffer Overflow",
      "cwe": "CWE-120",
      "severity": "high"
    },
    ...
  ]
}
```

---

## Usage Examples

### Generate Explanation

```python
from app.explainer import SecurityExplainer

explainer = SecurityExplainer()

# Simple explanation
explanation = explainer.explain("buffer_overflow")

# Detailed explanation with context
explanation = explainer.explain(
    vulnerability_type="sql_injection",
    code="query = f'SELECT * FROM users WHERE id = {user_id}'",
    context={
        "file_path": "database.py",
        "line_number": 25,
        "function_name": "get_user",
        "confidence": 0.98,
        "publicly_accessible": True
    }
)

# Access components
print(f"Severity: {explanation['severity']['severity']}")
print(f"Score: {explanation['severity']['score']}/10")
print(f"CWE: {explanation['cwe']['id']} - {explanation['cwe']['name']}")
print(f"\nSummary:\n{explanation['summary']}")
print(f"\nRemediation:")
for step in explanation['remediation']['steps']:
    print(f"  - {step}")
```

### Generate Report

```python
# Markdown report
markdown_report = explainer.generate_report(
    vulnerability_type="command_injection",
    format="markdown"
)

# Save to file
with open("security_report.md", "w") as f:
    f.write(markdown_report)

# HTML report
html_report = explainer.generate_report(
    vulnerability_type="xss",
    format="html"
)
```

### Assess Severity

```python
from app.explainer import SeverityAssessor

assessor = SeverityAssessor()

# Basic assessment
assessment = assessor.assess("buffer_overflow")

# Context-aware assessment
assessment = assessor.assess(
    vulnerability_type="sql_injection",
    context={
        "confidence": 0.95,
        "in_production_code": True,
        "publicly_accessible": True,
        "requires_authentication": False,
        "uses_user_input": True
    }
)

print(f"Severity: {assessment['severity']}")
print(f"Score: {assessment['score']}/10")
print(f"Risk: {assessment['risk_level']}")
print(f"Metrics: {assessment['metrics']}")
```

---

## Example Output

### Buffer Overflow Explanation

```markdown
# Buffer Overflow

**Severity:** HIGH (Score: 8.5/10)

**Risk Level:** High - Should be fixed soon

## Summary

A buffer overflow occurs when data written to a buffer exceeds its 
allocated size, potentially overwriting adjacent memory.

## Technical Details

This vulnerability arises from using unsafe functions like strcpy(), 
strcat(), or sprintf() that don't perform bounds checking. When input 
exceeds the buffer size, it overwrites adjacent memory locations, which 
can include return addresses, function pointers, or other critical data 
structures.

## Why This Is Dangerous

Buffer overflows are extremely dangerous because they can lead to arbitrary 
code execution. Attackers can craft inputs that overwrite return addresses 
to redirect program execution to malicious code. This is one of the most 
common exploitation techniques and has been responsible for countless 
security breaches.

## CWE Information

**CWE-120:** Buffer Overflow

The program copies an input buffer to an output buffer without verifying 
that the size of the input buffer is less than the size of the output 
buffer, leading to a buffer overflow.

## Attack Scenario

### Buffer Overflow Attack

**Attack Steps:**
1. Attacker identifies input field that copies data to fixed-size buffer
2. Attacker crafts input larger than buffer size
3. Input overflows buffer and overwrites adjacent memory
4. Attacker overwrites return address or function pointers
5. Malicious code executes with application privileges

**Real-world example:** The Morris Worm (1988) exploited a buffer overflow 
in the Unix fingerd daemon, affecting thousands of systems.

## How to Fix

- Replace unsafe functions with safe alternatives (strncpy, strncat, snprintf)
- Always validate input length before copying
- Use modern languages with automatic bounds checking
- Enable compiler protections (stack canaries, ASLR, DEP)
- Perform thorough input validation

## Code Examples

### Vulnerable Code
```c
void copy_data(char *dest, char *src) {
    strcpy(dest, src);  // Vulnerable!
}
```

### Secure Code
```c
void copy_data(char *dest, char *src, size_t dest_size) {
    if (strlen(src) >= dest_size) {
        // Handle error
        return;
    }
    strncpy(dest, src, dest_size - 1);
    dest[dest_size - 1] = '\0';  // Ensure null termination
}
```

## Prevention Checklist

- [ ] Use safe string functions
- [ ] Validate all input lengths
- [ ] Enable compiler security features
- [ ] Use static analysis tools
- [ ] Conduct security code reviews
```

---

## Testing

### Test Explanation Engine

```bash
cd backend
venv\Scripts\activate
python test_phase7.py
```

**Expected Output:**
```
Phase 7 - Security Explanation Engine Test
============================================================

[1/4] Testing CWE Mapper...
✓ CWE Mapper working
  - CWE-78: OS Command Injection
  - Severity: critical
  - Impact: complete system compromise
  - Total CWEs: 10
  - Critical CWEs: 3

[2/4] Testing Severity Assessor...
✓ command_injection:
  - Severity: critical
  - Score: 9.5/10
  - Risk: Critical - Immediate action required
✓ xss:
  - Severity: medium
  - Score: 6.5/10
  - Risk: Medium - Should be addressed
✓ memory_leak:
  - Severity: medium
  - Score: 5.0/10
  - Risk: Medium - Should be addressed

[3/4] Testing Security Explainer...
✓ Explanation generated
  - Type: buffer_overflow
  - Severity: high
  - Score: 8.5/10
  - Has CWE info: True
  - Has attack scenario: True
  - Remediation steps: 5

[4/4] Testing Report Generation...
✓ Report generated
  - Format: markdown
  - Length: 2543 characters
  - Lines: 87

Phase 7 Test Complete!
```

### Test via API

```bash
# Start server
python main.py

# Get explanation
curl -X POST http://localhost:8080/api/v1/explainer/explain \
  -H "Content-Type: application/json" \
  -d '{
    "vulnerability_type": "sql_injection",
    "include_scenarios": true,
    "include_cwe": true
  }'

# Get CWE info
curl http://localhost:8080/api/v1/explainer/cwe/CWE-89

# List all CWEs
curl http://localhost:8080/api/v1/explainer/cwe

# Generate report
curl -X POST http://localhost:8080/api/v1/explainer/report \
  -H "Content-Type: application/json" \
  -d '{
    "vulnerability_type": "buffer_overflow",
    "format": "markdown"
  }'
```

---

## Integration with Detection

Enhance vulnerability detection with detailed explanations:

```python
from app.scanner import VulnerabilityDetector
from app.explainer import SecurityExplainer

# Detect vulnerability
detector = VulnerabilityDetector(...)
result = detector.detect(code, "c")

if result.prediction.is_vulnerable:
    # Generate detailed explanation
    explainer = SecurityExplainer()
    explanation = explainer.explain(
        vulnerability_type=result.prediction.vulnerability_type,
        code=code,
        context={
            "confidence": result.prediction.confidence
        }
    )
    
    # Use explanation in report
    print(f"Vulnerability: {explanation['cwe']['name']}")
    print(f"Severity: {explanation['severity']['severity']}")
    print(f"Risk: {explanation['severity']['risk_level']}")
    print(f"\nExplanation:\n{explanation['summary']}")
    print(f"\nHow to fix:")
    for step in explanation['remediation']['steps']:
        print(f"  - {step}")
```

---

## Benefits

1. **Educational**: Helps developers understand vulnerabilities
2. **Actionable**: Provides specific remediation steps
3. **Comprehensive**: Includes CWE, scenarios, examples
4. **Context-Aware**: Adjusts severity based on context
5. **Standardized**: Uses industry-standard CWE classifications
6. **Flexible**: Multiple output formats
7. **Detailed**: Real-world examples and attack scenarios

---

## Next Steps

With Phase 7 complete, you can:

1. **Integrate with PR comments** - Add detailed explanations to GitHub comments
2. **Generate security reports** - Create comprehensive security documentation
3. **Train developers** - Use explanations as learning material
4. **Customize templates** - Add organization-specific guidance
5. **Extend CWE database** - Add more vulnerability types
6. **Create dashboards** - Visualize vulnerability trends

---

**Phase 7 is complete! The security explanation engine provides comprehensive, educational vulnerability information.**

## Summary of All Phases

We've now completed 8 major phases:

1. ✅ **Project Initialization** - FastAPI backend
2. ✅ **Dataset Management** - Data loading & preprocessing
3. ✅ **Model Training** - CodeBERT fine-tuning
4. ✅ **Vulnerability Detection** - Real-time inference
5. ✅ **Code Parsing** - Tree-sitter AST analysis
6. ✅ **GitHub Integration** - Automated PR scanning
7. ✅ **Security Explanation** - Comprehensive vulnerability explanations
8. ✅ **Automated Fix Suggestion** - Intelligent code fix generation

The system is now a complete, production-ready security analysis platform with educational capabilities and automated remediation!
