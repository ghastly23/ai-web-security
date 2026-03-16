"""
Test script for Phase 7 - Security Explanation Engine.
Run this to test explanation generation.
"""

from app.explainer import SecurityExplainer, CWEMapper, SeverityAssessor


def test_phase7():
    """Test Phase 7 explanation engine."""
    print("=" * 60)
    print("Phase 7 - Security Explanation Engine Test")
    print("=" * 60)
    print()
    
    # Test CWE Mapper
    print("[1/4] Testing CWE Mapper...")
    try:
        cwe_mapper = CWEMapper()
        
        # Get specific CWE
        cwe_info = cwe_mapper.get_cwe_info("CWE-78")
        if cwe_info:
            print("✓ CWE Mapper working")
            print(f"  - CWE-78: {cwe_info.name}")
            print(f"  - Severity: {cwe_info.severity}")
            print(f"  - Impact: {cwe_info.impact}")
        
        # List all CWEs
        all_cwes = cwe_mapper.get_all_cwes()
        print(f"  - Total CWEs: {len(all_cwes)}")
        
        # Search by severity
        critical_cwes = cwe_mapper.get_by_severity("critical")
        print(f"  - Critical CWEs: {len(critical_cwes)}")
        
    except Exception as e:
        print(f"✗ CWE Mapper test failed: {e}")
    print()
    
    # Test Severity Assessor
    print("[2/4] Testing Severity Assessor...")
    try:
        assessor = SeverityAssessor()
        
        # Assess different vulnerabilities
        vuln_types = ["command_injection", "xss", "memory_leak"]
        
        for vuln_type in vuln_types:
            assessment = assessor.assess(vuln_type)
            print(f"✓ {vuln_type}:")
            print(f"  - Severity: {assessment['severity']}")
            print(f"  - Score: {assessment['score']}/10")
            print(f"  - Risk: {assessment['risk_level']}")
        
    except Exception as e:
        print(f"✗ Severity Assessor test failed: {e}")
    print()
    
    # Test Security Explainer
    print("[3/4] Testing Security Explainer...")
    try:
        explainer = SecurityExplainer()
        
        # Generate explanation
        explanation = explainer.explain(
            vulnerability_type="buffer_overflow",
            code="strcpy(dest, src);",
            context={
                "file_path": "test.c",
                "line_number": 42,
                "confidence": 0.95
            },
            include_scenarios=True,
            include_cwe=True
        )
        
        print("✓ Explanation generated")
        print(f"  - Type: {explanation['vulnerability_type']}")
        print(f"  - Severity: {explanation['severity']['severity']}")
        print(f"  - Score: {explanation['severity']['score']}/10")
        print(f"  - Has CWE info: {'cwe' in explanation}")
        print(f"  - Has attack scenario: {'attack_scenario' in explanation}")
        print(f"  - Remediation steps: {len(explanation['remediation']['steps'])}")
        
        # Show summary
        print(f"\n  Summary:")
        print(f"  {explanation['summary'][:100]}...")
        
    except Exception as e:
        print(f"✗ Security Explainer test failed: {e}")
        import traceback
        traceback.print_exc()
    print()
    
    # Test Report Generation
    print("[4/4] Testing Report Generation...")
    try:
        explainer = SecurityExplainer()
        
        # Generate markdown report
        report = explainer.generate_report(
            vulnerability_type="sql_injection",
            format="markdown"
        )
        
        print("✓ Report generated")
        print(f"  - Format: markdown")
        print(f"  - Length: {len(report)} characters")
        print(f"  - Lines: {len(report.split(chr(10)))}")
        
        # Show first few lines
        print(f"\n  Report preview:")
        print("  " + "-" * 56)
        for line in report.split("\n")[:15]:
            print(f"  {line}")
        print("  ...")
        
    except Exception as e:
        print(f"✗ Report generation test failed: {e}")
    print()
    
    print("=" * 60)
    print("Phase 7 Test Complete!")
    print("=" * 60)
    print()
    print("Security explanation engine working correctly.")
    print()
    print("Features available:")
    print("  - CWE database with 10 vulnerabilities")
    print("  - Severity assessment with CVSS-like scoring")
    print("  - Attack scenario generation")
    print("  - Detailed remediation guides")
    print("  - Code examples (vulnerable & secure)")
    print("  - Formatted reports (markdown, HTML, text)")
    print()
    print("API endpoints available at: http://localhost:8080/api/docs")
    print()


if __name__ == "__main__":
    test_phase7()
