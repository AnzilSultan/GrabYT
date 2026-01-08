"""
GrabYT - Queue Manager
Manages download queue with concurrency control
"""

import threading
import logging
from typing import List, Dict, Optional, Callable

from .models import DownloadItem, DownloadStatus
from .config import AppConfig
from .engine import DownloadEngine
from .utils import get_url_hash

logger = logging.getLogger(__name__)


class QueueManager:
    """Manages download queue with concurrency control"""
    
    def __init__(self, config: AppConfig, engine: DownloadEngine):
        self.config = config
        self.engine = engine
        self.queue: List[DownloadItem] = []
        self.active: List[DownloadItem] = []
        self.completed: List[DownloadItem] = []
        self._lock = threading.Lock()
        self._url_hashes: set = set()
        
        self.on_item_added: Optional[Callable[[DownloadItem], None]] = None
        self.on_item_updated: Optional[Callable[[DownloadItem], None]] = None
        self.on_item_removed: Optional[Callable[[DownloadItem], None]] = None
        self.on_queue_changed: Optional[Callable[[], None]] = None
    
    def add(self, item: DownloadItem) -> bool:
        """Add item to queue, returns False if duplicate"""
        url_hash = get_url_hash(item.url)
        
        with self._lock:
            if url_hash in self._url_hashes:
                return False
            
            self._url_hashes.add(url_hash)
            self.queue.append(item)
        
        if self.on_item_added:
            self.on_item_added(item)
        
        if self.on_queue_changed:
            self.on_queue_changed()
        
        if self.config.auto_start_downloads:
            self._process_queue()
        
        return True
    
    def remove(self, item_id: str):
        """Remove item from queue"""
        with self._lock:
            for lst in [self.queue, self.active, self.completed]:
                for item in lst:
                    if item.id == item_id:
                        lst.remove(item)
                        url_hash = get_url_hash(item.url)
                        self._url_hashes.discard(url_hash)
                        
                        if lst == self.active:
                            self.engine.cancel(item_id)
                        
                        if self.on_item_removed:
                            self.on_item_removed(item)
                        
                        if self.on_queue_changed:
                            self.on_queue_changed()
                        return
    
    def clear_completed(self):
        """Clear all completed downloads"""
        with self._lock:
            for item in self.completed:
                url_hash = get_url_hash(item.url)
                self._url_hashes.discard(url_hash)
            self.completed.clear()
        
        if self.on_queue_changed:
            self.on_queue_changed()
    
    def move_up(self, item_id: str):
        """Move item up in queue"""
        with self._lock:
            for i, item in enumerate(self.queue):
                if item.id == item_id and i > 0:
                    self.queue[i], self.queue[i-1] = self.queue[i-1], self.queue[i]
                    break
        
        if self.on_queue_changed:
            self.on_queue_changed()
    
    def move_down(self, item_id: str):
        """Move item down in queue"""
        with self._lock:
            for i, item in enumerate(self.queue):
                if item.id == item_id and i < len(self.queue) - 1:
                    self.queue[i], self.queue[i+1] = self.queue[i+1], self.queue[i]
                    break
        
        if self.on_queue_changed:
            self.on_queue_changed()
    
    def pause(self, item_id: str):
        """Pause a download"""
        with self._lock:
            for item in self.active:
                if item.id == item_id:
                    self.engine.pause(item_id)
                    item.status = DownloadStatus.PAUSED
                    if self.on_item_updated:
                        self.on_item_updated(item)
                    break
    
    def resume(self, item_id: str):
        """Resume a paused download"""
        with self._lock:
            for item in self.active:
                if item.id == item_id:
                    self.engine.resume(item_id)
                    item.status = DownloadStatus.DOWNLOADING
                    if self.on_item_updated:
                        self.on_item_updated(item)
                    break
    
    def cancel(self, item_id: str):
        """Cancel a download"""
        self.engine.cancel(item_id)
    
    def start_all(self):
        """Start processing queue"""
        self._process_queue()
    
    def pause_all(self):
        """Pause all active downloads"""
        with self._lock:
            for item in self.active:
                self.engine.pause(item.id)
                item.status = DownloadStatus.PAUSED
                if self.on_item_updated:
                    self.on_item_updated(item)
    
    def _process_queue(self):
        """Process next items in queue"""
        with self._lock:
            available_slots = self.config.max_concurrent_downloads - len(self.active)
            
            items_to_start = []
            for item in self.queue[:]:
                if len(items_to_start) >= available_slots:
                    break
                if item.status == DownloadStatus.PENDING:
                    items_to_start.append(item)
                    self.queue.remove(item)
                    self.active.append(item)
        
        for item in items_to_start:
            self.engine.download(
                item,
                progress_callback=self._on_progress,
                completion_callback=self._on_complete
            )
    
    def _on_progress(self, item: DownloadItem):
        """Handle progress update"""
        if self.on_item_updated:
            self.on_item_updated(item)
    
    def _on_complete(self, item: DownloadItem):
        """Handle download completion"""
        with self._lock:
            if item in self.active:
                self.active.remove(item)
            
            if item.status in [DownloadStatus.COMPLETE, DownloadStatus.ERROR, DownloadStatus.CANCELLED]:
                self.completed.append(item)
        
        if self.on_item_updated:
            self.on_item_updated(item)
        
        if self.on_queue_changed:
            self.on_queue_changed()
        
        self._process_queue()
    
    def get_all_items(self) -> List[DownloadItem]:
        """Get all items in order"""
        with self._lock:
            return self.active + self.queue + self.completed
    
    def get_stats(self) -> Dict:
        """Get queue statistics"""
        with self._lock:
            return {
                "active": len(self.active),
                "queued": len(self.queue),
                "completed": len([i for i in self.completed if i.status == DownloadStatus.COMPLETE]),
                "failed": len([i for i in self.completed if i.status == DownloadStatus.ERROR]),
            }
