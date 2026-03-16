"""
Simple cache for detection results.
"""

import hashlib
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from app.core.logging import logger


class DetectionCache:
    """In-memory cache for detection results."""
    
    def __init__(self, ttl_minutes: int = 60, max_size: int = 1000):
        """
        Initialize cache.
        
        Args:
            ttl_minutes: Time to live in minutes
            max_size: Maximum cache size
        """
        self.ttl = timedelta(minutes=ttl_minutes)
        self.max_size = max_size
        self._cache: Dict[str, Dict[str, Any]] = {}
        
        logger.info(f"DetectionCache initialized: ttl={ttl_minutes}min, max_size={max_size}")
    
    def _generate_key(self, code: str, language: str) -> str:
        """
        Generate cache key from code and language.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            str: Cache key
        """
        content = f"{language}:{code}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def get(self, code: str, language: str) -> Optional[Dict[str, Any]]:
        """
        Get cached result.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            Cached result or None
        """
        key = self._generate_key(code, language)
        
        if key in self._cache:
            entry = self._cache[key]
            
            # Check if expired
            if datetime.utcnow() - entry["timestamp"] > self.ttl:
                del self._cache[key]
                logger.debug(f"Cache expired: {key[:8]}...")
                return None
            
            logger.debug(f"Cache hit: {key[:8]}...")
            return entry["result"]
        
        logger.debug(f"Cache miss: {key[:8]}...")
        return None
    
    def set(self, code: str, language: str, result: Dict[str, Any]) -> None:
        """
        Store result in cache.
        
        Args:
            code: Source code
            language: Programming language
            result: Detection result
        """
        key = self._generate_key(code, language)
        
        # Evict oldest if cache is full
        if len(self._cache) >= self.max_size:
            oldest_key = min(
                self._cache.keys(),
                key=lambda k: self._cache[k]["timestamp"]
            )
            del self._cache[oldest_key]
            logger.debug(f"Cache evicted: {oldest_key[:8]}...")
        
        self._cache[key] = {
            "result": result,
            "timestamp": datetime.utcnow()
        }
        
        logger.debug(f"Cache stored: {key[:8]}...")
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()
        logger.info("Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "size": len(self._cache),
            "max_size": self.max_size,
            "ttl_minutes": self.ttl.total_seconds() / 60
        }
