"""
GitHub webhook and integration API endpoints.
"""

from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Request, Header, BackgroundTasks, status
from pydantic import BaseModel

from app.core.logging import logger
from app.github import WebhookVerifier, EventHandler
from app.services import CommitScannerService


router = APIRouter(prefix="/github", tags=["GitHub"])

# Initialize services
webhook_verifier = WebhookVerifier()
scanner_service = CommitScannerService()


class ScanCommitRequest(BaseModel):
    """Request model for manual commit scan."""
    
    repo_full_name: str
    commit_sha: str


class ScanPRRequest(BaseModel):
    """Request model for PR scan."""
    
    repo_full_name: str
    pr_number: int
    commit_sha: str


@router.post(
    "/webhook",
    status_code=status.HTTP_200_OK,
    summary="GitHub webhook endpoint"
)
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str = Header(None),
    x_github_delivery: str = Header(None),
    x_hub_signature_256: str = Header(None)
) -> Dict[str, str]:
    """
    Handle GitHub webhook events.
    
    Args:
        request: FastAPI request
        background_tasks: Background tasks
        x_github_event: Event type header
        x_github_delivery: Delivery ID header
        x_hub_signature_256: Signature header
        
    Returns:
        Dict: Response message
    """
    logger.info(f"Received GitHub webhook: {x_github_event} ({x_github_delivery})")
    
    # Get payload
    payload_bytes = await request.body()
    
    # Verify signature
    if not webhook_verifier.verify_signature(payload_bytes, x_hub_signature_256):
        logger.error("Webhook signature verification failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature"
        )
    
    # Parse payload
    try:
        payload = await request.json()
    except Exception as e:
        logger.error(f"Failed to parse payload: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payload"
        )
    
    # Handle event
    if x_github_event == "push":
        background_tasks.add_task(handle_push_event, payload)
    elif x_github_event == "pull_request":
        background_tasks.add_task(handle_pr_event, payload)
    elif x_github_event == "ping":
        logger.info("Received ping event")
    else:
        logger.info(f"Ignoring event type: {x_github_event}")
    
    return {"message": "Webhook received"}


async def handle_push_event(payload: Dict[str, Any]) -> None:
    """Handle push event in background."""
    try:
        event = EventHandler.parse_push_event(payload)
        
        if not event:
            logger.error("Failed to parse push event")
            return
        
        if not EventHandler.should_process_push(event):
            logger.info("Skipping push event")
            return
        
        repo_full_name = event.repository.full_name
        commit_sha = event.after
        
        logger.info(f"Processing push to {repo_full_name}: {commit_sha[:7]}")
        
        # Scan commit
        result = scanner_service.scan_commit(repo_full_name, commit_sha)
        
        if result.get("success"):
            logger.info(
                f"Push scan complete: {result.get('files_analyzed')} files, "
                f"{len(result.get('vulnerabilities', []))} vulnerabilities"
            )
        else:
            logger.error(f"Push scan failed: {result.get('error')}")
    
    except Exception as e:
        logger.error(f"Error handling push event: {e}")


async def handle_pr_event(payload: Dict[str, Any]) -> None:
    """Handle pull request event in background."""
    try:
        event = EventHandler.parse_pull_request_event(payload)
        
        if not event:
            logger.error("Failed to parse PR event")
            return
        
        if not EventHandler.should_process_pr(event):
            logger.info(f"Skipping PR event: {event.action}")
            return
        
        repo_full_name = event.repository.full_name
        pr_number = event.number
        commit_sha = event.pull_request.get("head", {}).get("sha")
        
        if not commit_sha:
            logger.error("No commit SHA in PR event")
            return
        
        logger.info(f"Processing PR #{pr_number} in {repo_full_name}")
        
        # Scan and comment
        result = scanner_service.scan_and_comment_pr(
            repo_full_name,
            pr_number,
            commit_sha
        )
        
        if result.get("success"):
            logger.info(
                f"PR scan complete: {result.get('files_analyzed')} files, "
                f"{len(result.get('vulnerabilities', []))} vulnerabilities, "
                f"comment posted: {result.get('comment_posted')}"
            )
        else:
            logger.error(f"PR scan failed: {result.get('error')}")
    
    except Exception as e:
        logger.error(f"Error handling PR event: {e}")


@router.post(
    "/scan/commit",
    summary="Manually scan commit"
)
async def scan_commit(request: ScanCommitRequest) -> Dict[str, Any]:
    """
    Manually trigger commit scan.
    
    Args:
        request: Scan request
        
    Returns:
        Dict: Scan results
    """
    logger.info(f"Manual commit scan: {request.repo_full_name}@{request.commit_sha[:7]}")
    
    try:
        result = scanner_service.scan_commit(
            request.repo_full_name,
            request.commit_sha
        )
        return result
    
    except Exception as e:
        logger.error(f"Commit scan failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scan failed: {str(e)}"
        )


@router.post(
    "/scan/pr",
    summary="Manually scan pull request"
)
async def scan_pr(request: ScanPRRequest) -> Dict[str, Any]:
    """
    Manually trigger PR scan and comment.
    
    Args:
        request: Scan request
        
    Returns:
        Dict: Scan results
    """
    logger.info(f"Manual PR scan: {request.repo_full_name}#{request.pr_number}")
    
    try:
        result = scanner_service.scan_and_comment_pr(
            request.repo_full_name,
            request.pr_number,
            request.commit_sha
        )
        return result
    
    except Exception as e:
        logger.error(f"PR scan failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scan failed: {str(e)}"
        )


@router.get(
    "/status",
    summary="Get GitHub integration status"
)
async def get_status() -> Dict[str, Any]:
    """
    Get GitHub integration status.
    
    Returns:
        Dict: Integration status
    """
    return {
        "github_configured": scanner_service.github_client.client is not None,
        "detector_loaded": scanner_service.detector is not None,
        "webhook_secret_configured": webhook_verifier.secret is not None
    }
