"""
GrabYT - Configuration Management
"""

import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import List
import logging

from .constants import CONFIG_FILE

logger = logging.getLogger(__name__)


@dataclass 
class AppConfig:
    """Application configuration with defaults"""
    download_path: str = str(Path.home() / "Downloads" / "GrabYT")
    
    # Quality preferences
    default_video_quality: str = "1080p"
    default_audio_format: str = "mp3"
    default_audio_bitrate: str = "320"
    prefer_vp9: bool = False
    prefer_av1: bool = False
    
    # Download behavior
    max_concurrent_downloads: int = 3
    auto_start_downloads: bool = True
    show_notifications: bool = True
    
    # File organization
    organize_by_channel: bool = False
    organize_by_playlist: bool = True
    organize_by_date: bool = False
    
    # Filename template
    filename_template: str = "%(title)s.%(ext)s"
    
    # Embedding options
    embed_thumbnail: bool = True
    embed_metadata: bool = True
    embed_chapters: bool = True
    
    # Subtitles
    download_subtitles: bool = False
    subtitle_languages: List[str] = field(default_factory=lambda: ["en"])
    auto_generated_subs: bool = True
    
    # UI preferences
    theme: str = "dark"
    accent_color: str = "Indigo"
    window_width: int = 1400
    window_height: int = 900
    
    # FFmpeg
    ffmpeg_path: str = ""
    
    # Misc
    check_updates: bool = True
    last_update_check: str = ""
    
    def save(self):
        CONFIG_FILE.write_text(json.dumps(asdict(self), indent=2))
        logger.info("Configuration saved")
    
    @classmethod
    def load(cls) -> 'AppConfig':
        if CONFIG_FILE.exists():
            try:
                data = json.loads(CONFIG_FILE.read_text())
                if 'subtitle_languages' not in data:
                    data['subtitle_languages'] = ["en"]
                return cls(**data)
            except Exception as e:
                logger.error(f"Failed to load config: {e}")
        return cls()
