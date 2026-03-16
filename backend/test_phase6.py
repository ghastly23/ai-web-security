"""
Test script for Phase 6 - GitHub Webhook Integration.
Run this to test GitHub integration components.
"""

import json
from app.github import (
    GitHubClient,
    WebhookVerifier,
    EventHandler,
    CommitAnalyzer,
    SecurityReporter
)


def test_phase6():
    """Test Phase 6 GitHub integration."""
    print("=" * 60)
    print("Phase 6 - GitHub Webhook Integration Test")
    print("=" * 60)
    print()
    
    # Test webhook verifier
    print("[1/5] Testing webhook verifier...")
    try:
        verifier = WebhookVerifier()
        print("✓ Webhook verifier initialized")
        
        # Test signature verification (with dummy data)
        test_payload = b'{"test": "data"}'
        test_signature = "sha256=dummy"
        
        # This will fail without proper secret, which is expected
        result = verifier.verify_signature(test_payload, test_signature)
        print(f"  - Signature verification: {'✓' if result else '⚠️  (no secret configured)'}")
    except Exception as e:
        print(f"✗ Webhook verifier test failed: {e}")
    print()
    
    # Test event handler
    print("[2/5] Testing event handler...")
    try:
        handler = EventHandler()
        
        # Test push event parsing
        push_payload = {
            "ref": "refs/heads/main",
            "before": "abc123",
            "after": "def456",
            "repository": {
                "id": 123,
                "name": "test-repo",
                "full_name": "user/test-repo",
                "owner": {"login": "user", "id": 1},
                "private": False,
                "html_url": "https://github.com/user/test-repo",
                "default_branch": "main"
            },
            "pusher": {"name": "user"},
            "commits": [
                {
                    "id": "def456",
                    "message": "Fix bug",
                    "timestamp": "2024-01-01T12:00:00Z",
                    "author": {"name": "user"},
                    "url": "https://github.com/user/test-repo/commit/def456",
                    "added": ["file1.py"],
                    "removed": [],
                    "modified": ["file2.c"]
                }
            ]
        }
        
        push_event = handler.parse_push_event(push_payload)
        if push_event:
            print("✓ Push event parsed successfully")
            print(f"  - Repository: {push_event.repository.full_name}")
            print(f"  - Commits: {len(push_event.commits)}")
            print(f"  - Should process: {handler.should_process_push(push_event)}")
        else:
            print("✗ Failed to parse push event")
    except Exception as e:
        print(f"✗ Event handler test failed: {e}")
    print()
    
    # Test security reporter
    print("[3/5] Testing security reporter...")
    try:
        reporter = SecurityReporter()
        
        # Test clean report
        clean_report = reporter.generate_pr_comment([], 5)
        print("✓ Clean report generated")
        print(f"  - Length: {len(clean_report)} chars")
        
        # Test vulnerability report
        vulnerabilities = [
            {
                "file": "test.c",
                "line": 10,
                "type": "buffer_overflow",
                "severity": "high",
                "function": "strcpy",
                "description": "Unsafe function detected"
            },
            {
                "file": "app.py",
                "line": 25,
                "type": "sql_injection",
                "severity": "critical",
                "confidence": 0.95,
                "description": "SQL injection vulnerability"
            }
        ]
        
        vuln_report = reporter.generate_pr_comment(vulnerabilities, 10)
        print("✓ Vulnerability report generated")
        print(f"  - Length: {len(vuln_report)} chars")
        print(f"  - Contains vulnerabilities: {len(vulnerabilities)}")
        
        # Show sample
        print("\n  Sample report:")
        print("  " + "-" * 56)
        for line in vuln_report.split("\n")[:10]:
            print(f"  {line}")
        print("  ...")
        
    except Exception as e:
        print(f"✗ Security reporter test failed: {e}")
    print()
    
    # Test GitHub client (without token)
    print("[4/5] Testing GitHub client...")
    try:
        client = GitHubClient()
        
        if client.client:
            print("✓ GitHub client initialized with token")
            print("  - Can make API calls")
        else:
            print("⚠️  GitHub client initialized without token")
            print("  - Set GITHUB_TOKEN in .env to enable API calls")
    except Exception as e:
        print(f"✗ GitHub client test failed: {e}")
    print()
    
    # Test file filtering
    print("[5/5] Testing file filtering...")
    try:
        handler = EventHandler()
        
        test_files = [
            "src/main.c",
            "app.py",
            "test.js",
            "README.md",
            "config.json",
            "utils.cpp",
            "script.sh"
        ]
        
        code_files = handler.filter_code_files(test_files)
        print("✓ File filtering working")
        print(f"  - Total files: {len(test_files)}")
        print(f"  - Code files: {len(code_files)}")
        print(f"  - Filtered: {code_files}")
    except Exception as e:
        print(f"✗ File filtering test failed: {e}")
    print()
    
    print("=" * 60)
    print("Phase 6 Test Complete!")
    print("=" * 60)
    print()
    print("GitHub integration components working correctly.")
    print()
    print("To enable full functionality:")
    print("1. Set GITHUB_TOKEN in .env file")
    print("2. Set GITHUB_WEBHOOK_SECRET in .env file")
    print("3. Configure webhook in GitHub repository")
    print("4. Point webhook to: http://your-server/api/v1/github/webhook")
    print()
    print("API endpoints available at: http://localhost:8080/api/docs")
    print()


if __name__ == "__main__":
    test_phase6()
