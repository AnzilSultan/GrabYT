"""
GrabYT - Data Models
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum, auto


class DownloadStatus(Enum):
    PENDING = auto()
    FETCHING_INFO = auto()
    DOWNLOADING = auto()
    PROCESSING = auto()
    MERGING = auto()
    COMPLETE = auto()
    ERROR = auto()
    PAUSED = auto()
    CANCELLED = auto()


class DownloadType(Enum):
    VIDEO = "video"
    AUDIO = "audio"
    PLAYLIST = "playlist"
    CHANNEL = "channel"


@dataclass
class FormatInfo:
    format_id: str
    ext: str
    resolution: str
    fps: Optional[int]
    vcodec: str
    acodec: str
    filesize: Optional[int]
    tbr: Optional[float]
    quality_label: str
    
    @property
    def display_name(self) -> str:
        size_str = self._format_size(self.filesize) if self.filesize else "~"
        return f"{self.quality_label} ({self.ext}) - {size_str}"
    
    @staticmethod
    def _format_size(size: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"


@dataclass
class MediaInfo:
    url: str
    title: str
    duration: int
    thumbnail_url: str
    channel: str
    upload_date: str
    description: str
    view_count: int
    formats: List[FormatInfo]
    is_playlist: bool = False
    playlist_count: int = 0
    playlist_title: str = ""
    chapters: List[Dict] = field(default_factory=list)
    subtitles: Dict = field(default_factory=dict)
    auto_captions: Dict = field(default_factory=dict)
    
    @property
    def duration_str(self) -> str:
        if self.duration <= 0:
            return "Live"
        hours, remainder = divmod(self.duration, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes}:{seconds:02d}"
    
    @property
    def view_count_str(self) -> str:
        if self.view_count >= 1_000_000:
            return f"{self.view_count / 1_000_000:.1f}M views"
        if self.view_count >= 1_000:
            return f"{self.view_count / 1_000:.1f}K views"
        return f"{self.view_count} views"


@dataclass
class DownloadItem:
    id: str
    url: str
    title: str = "Fetching..."
    thumbnail_url: str = ""
    status: DownloadStatus = DownloadStatus.PENDING
    progress: float = 0.0
    speed: str = ""
    eta: str = ""
    filesize: str = ""
    downloaded: str = ""
    output_path: str = ""
    error_message: str = ""
    download_type: DownloadType = DownloadType.VIDEO
    format_id: str = "best"
    quality: str = "Best"
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    media_info: Optional[MediaInfo] = None
    playlist_index: int = 0
    playlist_total: int = 0
    embed_thumbnail: bool = False
    embed_metadata: bool = True
    download_subtitles: bool = False
    subtitle_langs: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "status": self.status.name,
            "output_path": self.output_path,
            "download_type": self.download_type.value,
            "quality": self.quality,
            "created_at": self.created_at.isoformat(),
        }
