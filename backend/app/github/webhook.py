"""
GitHub webhook signature verification.
"""

import hmac
import hashlib
from typing import Optional

from app.core.logging import logger
from app.core.config import settings


class WebhookVerifier:
    """Verifier for GitHub webhook signatures."""
    
    def __init__(self, secret: Optional[str] = None):
        """
        Initialize webhook verifier.
        
        Args:
            secret: Webhook secret
        """
        self.secret = secret or settings.github_webhook_secret
        
        if not self.secret:
            logger.warning("GitHub webhook secret not configured")
    
    def verify_signature(self, payload: bytes, signature: str) -> bool:
        """
        Verify webhook signature.
        
        Args:
            payload: Request payload bytes
            signature: X-Hub-Signature-256 header value
            
        Returns:
            bool: True if signature is valid
        """
        if not self.secret:
            logger.warning("Webhook secret not configured, skipping verification")
            return True
        
        if not signature:
            logger.error("No signature provided")
            return False
        
        # GitHub sends signature as "sha256=<hash>"
        if not signature.startswith("sha256="):
            logger.error("Invalid signature format")
            return False
        
        expected_signature = signature.split("=")[1]
        
        # Calculate HMAC
        mac = hmac.new(
            self.secret.encode('utf-8'),
            msg=payload,
            digestmod=hashlib.sha256
        )
        calculated_signature = mac.hexdigest()
        
        # Compare signatures
        is_valid = hmac.compare_digest(calculated_signature, expected_signature)
        
        if not is_valid:
            logger.error("Signature verification failed")
        
        return is_valid
    
    def get_event_type(self, headers: dict) -> Optional[str]:
        """
        Get event type from headers.
        
        Args:
            headers: Request headers
            
        Returns:
            str: Event type or None
        """
        return headers.get("X-GitHub-Event")
    
    def get_delivery_id(self, headers: dict) -> Optional[str]:
        """
        Get delivery ID from headers.
        
        Args:
            headers: Request headers
            
        Returns:
            str: Delivery ID or None
        """
        return headers.get("X-GitHub-Delivery")
