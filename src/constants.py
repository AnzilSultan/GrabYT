"""
GrabYT - Constants and Theme System
"""

from pathlib import Path
import sys
import os

# Application Info
APP_NAME = "GrabYT"
APP_VERSION = "1.0.0"

# Paths
CONFIG_DIR = Path.home() / ".grabyt"
CONFIG_FILE = CONFIG_DIR / "config.json"
LOG_FILE = CONFIG_DIR / "grabyt.log"
CACHE_DIR = CONFIG_DIR / "cache"
THUMBNAIL_CACHE = CACHE_DIR / "thumbnails"

# Ensure directories exist
CONFIG_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)
THUMBNAIL_CACHE.mkdir(exist_ok=True)


def get_app_path():
    """Get the application root path (works for both dev and frozen exe)"""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent
    return Path(__file__).parent.parent


def get_icon_path():
    """Get the icon path for the application"""
    app_path = get_app_path()
    ico_path = app_path / "Icon.ico"
    if ico_path.exists():
        return str(ico_path)
    # Try alternate locations
    for name in ["Icon.ico", "icon.ico"]:
        path = app_path / name
        if path.exists():
            return str(path)
    return None


def get_icon_png_path():
    """Get the PNG icon path"""
    app_path = get_app_path()
    for name in ["Icon.png", "icon.png"]:
        path = app_path / name
        if path.exists():
            return str(path)
    return None


class ThemeColors:
    """Premium dark theme color palette"""
    
    # Background layers
    BG_DARKEST = "#0D0D0F"
    BG_DARK = "#131316"
    BG_MEDIUM = "#1A1A1F"
    BG_LIGHT = "#222228"
    BG_LIGHTER = "#2A2A32"
    BG_HOVER = "#32323C"
    
    # Accent colors
    ACCENT_PRIMARY = "#6366F1"
    ACCENT_PRIMARY_HOVER = "#818CF8"
    ACCENT_SECONDARY = "#8B5CF6"
    ACCENT_SUCCESS = "#10B981"
    ACCENT_WARNING = "#F59E0B"
    ACCENT_ERROR = "#EF4444"
    ACCENT_INFO = "#3B82F6"
    
    # Text colors
    TEXT_PRIMARY = "#F9FAFB"
    TEXT_SECONDARY = "#9CA3AF"
    TEXT_TERTIARY = "#6B7280"
    TEXT_MUTED = "#4B5563"
    
    # Border colors
    BORDER_SUBTLE = "#27272A"
    BORDER_DEFAULT = "#3F3F46"
    BORDER_FOCUS = "#6366F1"
    
    # Status colors
    STATUS_PENDING = "#6B7280"
    STATUS_DOWNLOADING = "#3B82F6"
    STATUS_PROCESSING = "#8B5CF6"
    STATUS_COMPLETE = "#10B981"
    STATUS_ERROR = "#EF4444"
    STATUS_PAUSED = "#F59E0B"


class AccentThemes:
    """Available accent color themes"""
    THEMES = {
        "Indigo": {"primary": "#6366F1", "hover": "#818CF8"},
        "Purple": {"primary": "#8B5CF6", "hover": "#A78BFA"},
        "Blue": {"primary": "#3B82F6", "hover": "#60A5FA"},
        "Cyan": {"primary": "#06B6D4", "hover": "#22D3EE"},
        "Emerald": {"primary": "#10B981", "hover": "#34D399"},
        "Rose": {"primary": "#F43F5E", "hover": "#FB7185"},
        "Orange": {"primary": "#F97316", "hover": "#FB923C"},
    }
