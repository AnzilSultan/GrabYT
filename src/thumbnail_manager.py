"""
GrabYT - Thumbnail Manager
Manages thumbnail fetching and caching
"""

import hashlib
import threading
import logging
from pathlib import Path
from typing import Dict, Tuple, Callable, Optional, List
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import requests
from PIL import Image, ImageDraw, ImageTk

from .constants import THUMBNAIL_CACHE

logger = logging.getLogger(__name__)


class ThumbnailManager:
    """Manages thumbnail fetching and caching"""
    
    def __init__(self):
        self._cache: Dict[str, ImageTk.PhotoImage] = {}
        self._executor = ThreadPoolExecutor(max_workers=4)
        self._pending: Dict[str, List[Callable]] = {}
        self._lock = threading.Lock()
    
    def get_thumbnail(
        self,
        url: str,
        size: Tuple[int, int],
        callback: Callable[[Optional[ImageTk.PhotoImage]], None],
        rounded: bool = True
    ):
        """Get thumbnail asynchronously"""
        if not url:
            callback(None)
            return
        
        cache_key = f"{url}_{size[0]}x{size[1]}_{rounded}"
        
        with self._lock:
            if cache_key in self._cache:
                callback(self._cache[cache_key])
                return
            
            if cache_key in self._pending:
                self._pending[cache_key].append(callback)
                return
            
            self._pending[cache_key] = [callback]
        
        def _fetch():
            try:
                disk_cache = THUMBNAIL_CACHE / f"{hashlib.md5(cache_key.encode()).hexdigest()}.png"
                
                if disk_cache.exists():
                    img = Image.open(disk_cache)
                else:
                    response = requests.get(url, timeout=10)
                    response.raise_for_status()
                    img = Image.open(BytesIO(response.content))
                    
                    img = img.resize(size, Image.Resampling.LANCZOS)
                    
                    if rounded:
                        img = self._round_corners(img, 12)
                    
                    img.save(disk_cache, 'PNG')
                
                photo = ImageTk.PhotoImage(img)
                
                with self._lock:
                    self._cache[cache_key] = photo
                    callbacks = self._pending.pop(cache_key, [])
                
                for cb in callbacks:
                    cb(photo)
                    
            except Exception as e:
                logger.debug(f"Failed to load thumbnail: {e}")
                with self._lock:
                    callbacks = self._pending.pop(cache_key, [])
                for cb in callbacks:
                    cb(None)
        
        self._executor.submit(_fetch)
    
    def _round_corners(self, img: Image.Image, radius: int) -> Image.Image:
        """Apply rounded corners to image"""
        mask = Image.new('L', img.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([0, 0, img.size[0], img.size[1]], radius, fill=255)
        
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        output = Image.new('RGBA', img.size, (0, 0, 0, 0))
        output.paste(img, (0, 0))
        output.putalpha(mask)
        
        return output
    
    def clear_cache(self):
        """Clear all cached thumbnails"""
        with self._lock:
            self._cache.clear()
