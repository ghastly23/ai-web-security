"""
Commit scanning service with Hybrid Detection.
"""

from typing import Dict, Any, Optional
from pathlib import Path

from app.core.logging import logger
from app.github import GitHubClient, CommitAnalyzer, SecurityReporter
from app.scanner.hybrid_detector import HybridDetector, DetectionMode


class CommitScannerService:
    """Service for scanning commits and posting results."""
    
    def __init__(self):
        """Initialize commit scanner service."""
        self.github_client = GitHubClient()
        self.detector = None
        self.analyzer = None
        
        # Try to load detector
        self._initialize_detector()
        
        logger.info("CommitScannerService initialized")
    
    def _initialize_detector(self) -> None:
        """Initialize hybrid detector."""
        try:
            model_path = Path("model_weights/final_model")
            if model_path.exists():
                self.detector = HybridDetector(
                    model_path=str(model_path),
                    device="cpu",
                    mode=DetectionMode.HYBRID
                )
                logger.info("Hybrid detector loaded with ML model")
            else:
                self.detector = HybridDetector(
                    model_path=None,
                    device="cpu",
                    mode=DetectionMode.AST_ONLY
                )
                logger.warning("Model not found, using AST-only hybrid mode")
        except Exception as e:
            logger.error(f"Failed to load detector: {e}")
    
    def scan_commit(
        self,
        repo_full_name: str,
        commit_sha: str
    ) -> Dict[str, Any]:
        """
        Scan commit for vulnerabilities.
        
        Args:
            repo_full_name: Repository full name
            commit_sha: Commit SHA
            
        Returns:
            Dict: Scan results
        """
        logger.info(f"Scanning commit {commit_sha[:7]} in {repo_full_name}")
        
        # Initialize analyzer
        if not self.analyzer:
            self.analyzer = CommitAnalyzer(self.github_client, self.detector)
        
        # Analyze commit
        result = self.analyzer.analyze_commit(repo_full_name, commit_sha)
        
        return result
    
    def scan_and_comment_pr(
        self,
        repo_full_name: str,
        pr_number: int,
        commit_sha: str
    ) -> Dict[str, Any]:
        """
        Scan commit and post comment on PR.
        
        Args:
            repo_full_name: Repository full name
            pr_number: Pull request number
            commit_sha: Commit SHA
            
        Returns:
            Dict: Scan results with comment status
        """
        logger.info(f"Scanning PR #{pr_number} in {repo_full_name}")
        
        # Scan commit
        scan_result = self.scan_commit(repo_full_name, commit_sha)
        
        if not scan_result.get("success"):
            return scan_result
        
        # Generate report
        vulnerabilities = scan_result.get("vulnerabilities", [])
        files_analyzed = scan_result.get("files_analyzed", 0)
        
        comment_body = SecurityReporter.generate_pr_comment(
            vulnerabilities,
            files_analyzed
        )
        
        # Post comment
        repo = self.github_client.get_repository(repo_full_name)
        if repo:
            comment_posted = self.github_client.post_comment(
                repo,
                pr_number,
                comment_body
            )
            
            scan_result["comment_posted"] = comment_posted
        else:
            scan_result["comment_posted"] = False
            scan_result["comment_error"] = "Failed to get repository"
        
        return scan_result
    
    def create_check_run(
        self,
        repo_full_name: str,
        commit_sha: str
    ) -> Dict[str, Any]:
        """
        Create check run for commit.
        
        Args:
            repo_full_name: Repository full name
            commit_sha: Commit SHA
            
        Returns:
            Dict: Check run result
        """
        logger.info(f"Creating check run for {commit_sha[:7]}")
        
        # Scan commit
        scan_result = self.scan_commit(repo_full_name, commit_sha)
        
        if not scan_result.get("success"):
            return scan_result
        
        # Generate check output
        vulnerabilities = scan_result.get("vulnerabilities", [])
        files_analyzed = scan_result.get("files_analyzed", 0)
        
        output = SecurityReporter.generate_check_output(
            vulnerabilities,
            files_analyzed
        )
        
        # Determine conclusion
        if vulnerabilities:
            # Check for critical/high severity
            has_critical = any(
                v.get("severity") in ["critical", "high"]
                for v in vulnerabilities
            )
            conclusion = "failure" if has_critical else "neutral"
        else:
            conclusion = "success"
        
        # Create check run
        repo = self.github_client.get_repository(repo_full_name)
        if repo:
            check_created = self.github_client.create_check_run(
                repo,
                commit_sha,
                name="Security Analysis",
                status="completed",
                conclusion=conclusion,
                output=output
            )
            
            scan_result["check_created"] = check_created
        else:
            scan_result["check_created"] = False
        
        return scan_result
