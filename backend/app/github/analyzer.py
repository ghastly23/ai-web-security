"""
Commit analyzer for vulnerability detection.
"""

from typing import List, Dict, Any, Optional
from pathlib import Path

from app.core.logging import logger
from app.github.client import GitHubClient
from app.scanner import VulnerabilityDetector
from app.analysis import ASTAnalyzer


class CommitAnalyzer:
    """Analyzer for commit vulnerability detection."""
    
    def __init__(
        self,
        github_client: GitHubClient,
        detector: Optional[VulnerabilityDetector] = None
    ):
        """
        Initialize commit analyzer.
        
        Args:
            github_client: GitHub API client
            detector: Vulnerability detector
        """
        self.github_client = github_client
        self.detector = detector
        self.ast_analyzer = ASTAnalyzer()
        
        logger.info("CommitAnalyzer initialized")
    
    def analyze_commit(
        self,
        repo_full_name: str,
        commit_sha: str
    ) -> Dict[str, Any]:
        """
        Analyze commit for vulnerabilities.
        
        Args:
            repo_full_name: Repository full name (owner/repo)
            commit_sha: Commit SHA
            
        Returns:
            Dict: Analysis results
        """
        logger.info(f"Analyzing commit {commit_sha[:7]} in {repo_full_name}")
        
        # Get repository
        repo = self.github_client.get_repository(repo_full_name)
        if not repo:
            return {
                "success": False,
                "error": "Failed to get repository"
            }
        
        # Get commit
        commit = self.github_client.get_commit(repo, commit_sha)
        if not commit:
            return {
                "success": False,
                "error": "Failed to get commit"
            }
        
        # Get changed files
        changed_files = self.github_client.get_changed_files(commit)
        
        # Filter code files
        code_files = self._filter_code_files(changed_files)
        
        if not code_files:
            logger.info("No code files to analyze")
            return {
                "success": True,
                "files_analyzed": 0,
                "vulnerabilities": []
            }
        
        # Analyze each file
        vulnerabilities = []
        for file_info in code_files:
            file_vulns = self._analyze_file(file_info)
            vulnerabilities.extend(file_vulns)
        
        logger.info(f"Found {len(vulnerabilities)} vulnerabilities in {len(code_files)} files")
        
        return {
            "success": True,
            "commit_sha": commit_sha,
            "files_analyzed": len(code_files),
            "vulnerabilities": vulnerabilities,
            "summary": self._create_summary(vulnerabilities)
        }
    
    def _filter_code_files(self, files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter to only code files with content."""
        code_extensions = {
            '.c', '.cpp', '.cc', '.h', '.hpp',
            '.py', '.js', '.ts', '.jsx', '.tsx',
            '.java', '.go', '.rs', '.php', '.rb'
        }
        
        code_files = []
        for file_info in files:
            filename = file_info.get("filename", "")
            ext = Path(filename).suffix.lower()
            
            if ext in code_extensions and file_info.get("content"):
                code_files.append(file_info)
        
        return code_files
    
    def _analyze_file(self, file_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze single file for vulnerabilities."""
        filename = file_info.get("filename", "")
        content = file_info.get("content", "")
        
        if not content:
            return []
        
        logger.info(f"Analyzing file: {filename}")
        
        vulnerabilities = []
        
        # Detect language
        language = self._detect_language(filename)
        
        # AST-based analysis
        try:
            ast_result = self.ast_analyzer.analyze(content, language)
            
            if ast_result.get("success"):
                for call in ast_result.get("dangerous_calls", []):
                    vulnerabilities.append({
                        "file": filename,
                        "line": call.get("line"),
                        "type": call.get("vulnerability_type"),
                        "function": call.get("function"),
                        "severity": "high",
                        "source": "ast_analysis",
                        "description": f"Dangerous function '{call.get('function')}' detected"
                    })
        except Exception as e:
            logger.error(f"AST analysis failed for {filename}: {e}")
        
        # ML-based detection (if detector available)
        if self.detector:
            try:
                result = self.detector.detect(
                    code=content,
                    language=language,
                    include_explanation=True,
                    include_fix=False
                )
                
                if result.prediction.is_vulnerable:
                    vulnerabilities.append({
                        "file": filename,
                        "line": None,
                        "type": result.prediction.vulnerability_type,
                        "severity": result.prediction.severity,
                        "confidence": result.prediction.confidence,
                        "source": "ml_detection",
                        "description": result.prediction.explanation
                    })
            except Exception as e:
                logger.error(f"ML detection failed for {filename}: {e}")
        
        return vulnerabilities
    
    def _detect_language(self, filename: str) -> str:
        """Detect programming language from filename."""
        ext_map = {
            '.c': 'c',
            '.h': 'c',
            '.cpp': 'cpp',
            '.cc': 'cpp',
            '.hpp': 'cpp',
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'javascript',
            '.jsx': 'javascript',
            '.tsx': 'javascript',
            '.java': 'java',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby'
        }
        
        ext = Path(filename).suffix.lower()
        return ext_map.get(ext, 'c')
    
    def _create_summary(self, vulnerabilities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create vulnerability summary."""
        if not vulnerabilities:
            return {
                "total": 0,
                "by_severity": {},
                "by_type": {}
            }
        
        by_severity = {}
        by_type = {}
        
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "unknown")
            vuln_type = vuln.get("type", "unknown")
            
            by_severity[severity] = by_severity.get(severity, 0) + 1
            by_type[vuln_type] = by_type.get(vuln_type, 0) + 1
        
        return {
            "total": len(vulnerabilities),
            "by_severity": by_severity,
            "by_type": by_type
        }
