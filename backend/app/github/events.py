"""
GitHub webhook event models and handlers.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class GitHubUser(BaseModel):
    """GitHub user model."""
    
    login: str
    id: int
    avatar_url: Optional[str] = None


class GitHubRepository(BaseModel):
    """GitHub repository model."""
    
    id: int
    name: str
    full_name: str
    owner: GitHubUser
    private: bool
    html_url: str
    default_branch: str


class GitHubCommit(BaseModel):
    """GitHub commit model."""
    
    id: str
    message: str
    timestamp: datetime
    author: Dict[str, Any]
    url: str
    added: List[str] = Field(default_factory=list)
    removed: List[str] = Field(default_factory=list)
    modified: List[str] = Field(default_factory=list)


class PushEvent(BaseModel):
    """GitHub push event model."""
    
    ref: str
    before: str
    after: str
    repository: GitHubRepository
    pusher: Dict[str, Any]
    commits: List[GitHubCommit]
    head_commit: Optional[GitHubCommit] = None


class PullRequestEvent(BaseModel):
    """GitHub pull request event model."""
    
    action: str
    number: int
    pull_request: Dict[str, Any]
    repository: GitHubRepository
    sender: GitHubUser


class WebhookEvent(BaseModel):
    """Generic webhook event model."""
    
    event_type: str
    delivery_id: str
    payload: Dict[str, Any]
    received_at: datetime = Field(default_factory=datetime.utcnow)


class EventHandler:
    """Handler for GitHub webhook events."""
    
    @staticmethod
    def parse_push_event(payload: Dict[str, Any]) -> Optional[PushEvent]:
        """
        Parse push event payload.
        
        Args:
            payload: Event payload
            
        Returns:
            PushEvent or None
        """
        try:
            return PushEvent(**payload)
        except Exception as e:
            from app.core.logging import logger
            logger.error(f"Failed to parse push event: {e}")
            return None
    
    @staticmethod
    def parse_pull_request_event(payload: Dict[str, Any]) -> Optional[PullRequestEvent]:
        """
        Parse pull request event payload.
        
        Args:
            payload: Event payload
            
        Returns:
            PullRequestEvent or None
        """
        try:
            return PullRequestEvent(**payload)
        except Exception as e:
            from app.core.logging import logger
            logger.error(f"Failed to parse PR event: {e}")
            return None
    
    @staticmethod
    def should_process_push(event: PushEvent) -> bool:
        """
        Check if push event should be processed.
        
        Args:
            event: Push event
            
        Returns:
            bool: True if should process
        """
        # Skip if no commits
        if not event.commits:
            return False
        
        # Skip if branch is deleted
        if event.after == "0000000000000000000000000000000000000000":
            return False
        
        return True
    
    @staticmethod
    def should_process_pr(event: PullRequestEvent) -> bool:
        """
        Check if PR event should be processed.
        
        Args:
            event: Pull request event
            
        Returns:
            bool: True if should process
        """
        # Process on opened, synchronize, reopened
        return event.action in ["opened", "synchronize", "reopened"]
    
    @staticmethod
    def get_changed_files_from_push(event: PushEvent) -> List[str]:
        """
        Get list of changed files from push event.
        
        Args:
            event: Push event
            
        Returns:
            List[str]: Changed file paths
        """
        changed_files = set()
        
        for commit in event.commits:
            changed_files.update(commit.added)
            changed_files.update(commit.modified)
        
        return list(changed_files)
    
    @staticmethod
    def filter_code_files(files: List[str]) -> List[str]:
        """
        Filter to only code files.
        
        Args:
            files: List of file paths
            
        Returns:
            List[str]: Filtered code files
        """
        code_extensions = {
            '.c', '.cpp', '.cc', '.h', '.hpp',
            '.py', '.js', '.ts', '.jsx', '.tsx',
            '.java', '.go', '.rs', '.php', '.rb'
        }
        
        code_files = []
        for file in files:
            ext = '.' + file.split('.')[-1] if '.' in file else ''
            if ext.lower() in code_extensions:
                code_files.append(file)
        
        return code_files
