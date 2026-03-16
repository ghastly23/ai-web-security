"""
GitHub API client wrapper.
"""

from typing import Optional, List, Dict, Any
from github import Github, GithubException
from github.Repository import Repository
from github.PullRequest import PullRequest
from github.Commit import Commit

from app.core.logging import logger
from app.core.config import settings


class GitHubClient:
    """Client for GitHub API interactions."""
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client.
        
        Args:
            token: GitHub personal access token
        """
        self.token = token or settings.github_token
        
        if not self.token:
            logger.warning("GitHub token not configured")
            self.client = None
        else:
            self.client = Github(self.token)
            logger.info("GitHub client initialized")
    
    def get_repository(self, repo_full_name: str) -> Optional[Repository]:
        """
        Get repository by full name.
        
        Args:
            repo_full_name: Repository full name (owner/repo)
            
        Returns:
            Repository or None
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return None
        
        try:
            repo = self.client.get_repo(repo_full_name)
            logger.info(f"Retrieved repository: {repo_full_name}")
            return repo
        except GithubException as e:
            logger.error(f"Failed to get repository {repo_full_name}: {e}")
            return None
    
    def get_commit(self, repo: Repository, sha: str) -> Optional[Commit]:
        """
        Get commit by SHA.
        
        Args:
            repo: Repository object
            sha: Commit SHA
            
        Returns:
            Commit or None
        """
        try:
            commit = repo.get_commit(sha)
            logger.info(f"Retrieved commit: {sha[:7]}")
            return commit
        except GithubException as e:
            logger.error(f"Failed to get commit {sha}: {e}")
            return None
    
    def get_pull_request(self, repo: Repository, pr_number: int) -> Optional[PullRequest]:
        """
        Get pull request by number.
        
        Args:
            repo: Repository object
            pr_number: Pull request number
            
        Returns:
            PullRequest or None
        """
        try:
            pr = repo.get_pull(pr_number)
            logger.info(f"Retrieved PR #{pr_number}")
            return pr
        except GithubException as e:
            logger.error(f"Failed to get PR #{pr_number}: {e}")
            return None
    
    def get_changed_files(self, commit: Commit) -> List[Dict[str, Any]]:
        """
        Get changed files in commit.
        
        Args:
            commit: Commit object
            
        Returns:
            List of changed files with content
        """
        changed_files = []
        
        try:
            for file in commit.files:
                file_info = {
                    "filename": file.filename,
                    "status": file.status,
                    "additions": file.additions,
                    "deletions": file.deletions,
                    "changes": file.changes,
                    "patch": file.patch if hasattr(file, 'patch') else None
                }
                
                # Get file content if it's a supported language
                if file.status in ["added", "modified"]:
                    try:
                        content = commit.repo.get_contents(file.filename, ref=commit.sha)
                        if hasattr(content, 'decoded_content'):
                            file_info["content"] = content.decoded_content.decode('utf-8')
                    except Exception as e:
                        logger.warning(f"Could not get content for {file.filename}: {e}")
                
                changed_files.append(file_info)
            
            logger.info(f"Retrieved {len(changed_files)} changed files")
        except Exception as e:
            logger.error(f"Failed to get changed files: {e}")
        
        return changed_files
    
    def post_comment(
        self,
        repo: Repository,
        pr_number: int,
        body: str
    ) -> bool:
        """
        Post comment on pull request.
        
        Args:
            repo: Repository object
            pr_number: Pull request number
            body: Comment body
            
        Returns:
            bool: Success status
        """
        try:
            pr = self.get_pull_request(repo, pr_number)
            if pr:
                pr.create_issue_comment(body)
                logger.info(f"Posted comment on PR #{pr_number}")
                return True
        except GithubException as e:
            logger.error(f"Failed to post comment: {e}")
        
        return False
    
    def post_review_comment(
        self,
        repo: Repository,
        pr_number: int,
        commit_sha: str,
        path: str,
        line: int,
        body: str
    ) -> bool:
        """
        Post review comment on specific line.
        
        Args:
            repo: Repository object
            pr_number: Pull request number
            commit_sha: Commit SHA
            path: File path
            line: Line number
            body: Comment body
            
        Returns:
            bool: Success status
        """
        try:
            pr = self.get_pull_request(repo, pr_number)
            if pr:
                pr.create_review_comment(
                    body=body,
                    commit=repo.get_commit(commit_sha),
                    path=path,
                    line=line
                )
                logger.info(f"Posted review comment on {path}:{line}")
                return True
        except GithubException as e:
            logger.error(f"Failed to post review comment: {e}")
        
        return False
    
    def create_check_run(
        self,
        repo: Repository,
        commit_sha: str,
        name: str,
        status: str,
        conclusion: Optional[str] = None,
        output: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Create check run for commit.
        
        Args:
            repo: Repository object
            commit_sha: Commit SHA
            name: Check run name
            status: Status (queued, in_progress, completed)
            conclusion: Conclusion (success, failure, neutral, etc.)
            output: Check run output
            
        Returns:
            bool: Success status
        """
        try:
            commit = repo.get_commit(commit_sha)
            check_run = commit.create_check_run(
                name=name,
                status=status,
                conclusion=conclusion,
                output=output
            )
            logger.info(f"Created check run: {name}")
            return True
        except Exception as e:
            logger.error(f"Failed to create check run: {e}")
        
        return False
    
    def get_file_content(
        self,
        repo: Repository,
        path: str,
        ref: str = "main"
    ) -> Optional[str]:
        """
        Get file content from repository.
        
        Args:
            repo: Repository object
            path: File path
            ref: Branch/commit reference
            
        Returns:
            str: File content or None
        """
        try:
            content = repo.get_contents(path, ref=ref)
            if hasattr(content, 'decoded_content'):
                return content.decoded_content.decode('utf-8')
        except Exception as e:
            logger.error(f"Failed to get file content {path}: {e}")
        
        return None
