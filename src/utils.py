"""
GrabYT - Utility Functions
"""

import re
import hashlib
import subprocess
import sys
from typing import Tuple


def format_speed(speed: float) -> str:
    """Format download speed"""
    if speed is None or speed <= 0:
        return ""
    for unit in ['B/s', 'KB/s', 'MB/s', 'GB/s']:
        if speed < 1024:
            return f"{speed:.1f} {unit}"
        speed /= 1024
    return f"{speed:.1f} TB/s"


def format_size(size: int) -> str:
    """Format file size"""
    if size is None or size <= 0:
        return ""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def format_eta(seconds: float) -> str:
    """Format ETA"""
    if seconds is None or seconds <= 0:
        return ""
    if seconds < 60:
        return f"{int(seconds)}s"
    if seconds < 3600:
        return f"{int(seconds // 60)}m {int(seconds % 60)}s"
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    return f"{hours}h {minutes}m"


def is_valid_url(url: str) -> bool:
    """Check if URL is potentially valid for yt-dlp"""
    if not url or not url.strip():
        return False
    url_patterns = [
        r'https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+',
        r'https?://(?:www\.)?youtube\.com/playlist\?list=[\w-]+',
        r'https?://(?:www\.)?youtube\.com/channel/[\w-]+',
        r'https?://(?:www\.)?youtube\.com/@[\w-]+',
        r'https?://(?:www\.)?youtube\.com/shorts/[\w-]+',
        r'https?://youtu\.be/[\w-]+',
        r'https?://(?:www\.)?vimeo\.com/\d+',
        r'https?://(?:www\.)?twitter\.com/\w+/status/\d+',
        r'https?://(?:www\.)?x\.com/\w+/status/\d+',
        r'https?://(?:www\.)?tiktok\.com/@[\w.]+/video/\d+',
        r'https?://(?:www\.)?instagram\.com/(?:p|reel)/[\w-]+',
        r'https?://(?:www\.)?twitch\.tv/videos/\d+',
        r'https?://(?:www\.)?dailymotion\.com/video/[\w]+',
        r'https?://(?:www\.)?facebook\.com/.+/videos/\d+',
        r'https?://.*',
    ]
    return any(re.match(pattern, url.strip()) for pattern in url_patterns)


def get_url_hash(url: str) -> str:
    """Get hash for URL (for duplicate detection)"""
    return hashlib.md5(url.encode()).hexdigest()[:12]


def check_ffmpeg() -> Tuple[bool, str]:
    """Check if FFmpeg is available"""
    try:
        flags = subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            creationflags=flags
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            return True, version_line
    except FileNotFoundError:
        pass
    except Exception:
        pass
    return False, ""


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for Windows compatibility"""
    return re.sub(r'[<>:"/\\|?*]', '_', filename)
