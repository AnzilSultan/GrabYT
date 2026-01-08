"""
GrabYT - Main Application Window
Primary UI orchestration and layout management
"""

import customtkinter as ctk
import uuid
import os
import subprocess
import sys
import ctypes
from pathlib import Path
from typing import Dict, Optional
from tkinter import TclError, filedialog

from .constants import ThemeColors, APP_NAME, APP_VERSION, AccentThemes, get_icon_path
from .config import AppConfig
from .models import DownloadItem, DownloadStatus, DownloadType
from .engine import DownloadEngine
from .queue_manager import QueueManager
from .thumbnail_manager import ThumbnailManager
from .ui_components import DownloadCard, ToastNotification, EmptyState
from .settings_panel import SettingsPanel
from .utils import is_valid_url, check_ffmpeg


class MainWindow(ctk.CTk):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize systems
        self.config = AppConfig.load()
        self.engine = DownloadEngine(self.config)
        self.queue = QueueManager(self.config, self.engine)
        self.thumbnail_manager = ThumbnailManager()
        
        # UI state
        self._download_cards: Dict[str, DownloadCard] = {}
        self._current_media_info = None
        self._settings_visible = False
        
        # Configure window
        self._setup_window()
        self._setup_theme()
        self._setup_ui()
        self._setup_callbacks()
        
        # Check FFmpeg on startup
        self._check_ffmpeg_status()
        
        # Enable drag and drop
        self._setup_drag_drop()
    
    def _setup_window(self):
        """Configure main window"""
        self.title(f"{APP_NAME}")
        self.minsize(1000, 700)
        
        # Set window icon BEFORE overrideredirect
        icon_path = get_icon_path()
        if icon_path:
            try:
                self.iconbitmap(icon_path)
            except:
                pass
        
        # Remove default title bar for custom draggable header
        self.overrideredirect(True)
        
        # Fix taskbar visibility on Windows
        if sys.platform == 'win32':
            self.after(10, self._fix_taskbar_visibility)
        
        # Variables for window dragging
        self._drag_start_x = 0
        self._drag_start_y = 0
        
        # Maximize state
        self._is_maximized = False
        self._restore_geometry = None
        
        # Center on screen with proper geometry
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        win_width = min(self.config.window_width, screen_width - 100)
        win_height = min(self.config.window_height, screen_height - 100)
        x = max(50, (screen_width - win_width) // 2)
        y = max(50, (screen_height - win_height) // 2)
        self.geometry(f"{win_width}x{win_height}+{x}+{y}")
        
        # Save window size on close
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _setup_theme(self):
        """Configure application theme"""
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        self.configure(fg_color=ThemeColors.BG_DARKEST)
        
        # Update accent colors based on config
        accent = AccentThemes.THEMES.get(self.config.accent_color, AccentThemes.THEMES["Indigo"])
        ThemeColors.ACCENT_PRIMARY = accent["primary"]
        ThemeColors.ACCENT_PRIMARY_HOVER = accent["hover"]
        
        # Update border focus color to match accent
        ThemeColors.BORDER_FOCUS = accent["primary"]
    
    def _setup_ui(self):
        """Build main UI layout"""
        # Create resize grips at edges
        self._create_resize_grips()
        
        # Main container
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=4, pady=4)
        
        # Header
        self._create_header()
        
        # Content area (sidebar + main)
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)
        
        # Left sidebar
        self._create_sidebar()
        
        # Main content
        self._create_main_content()
        
        # Toast container (for notifications)
        self.toast_container = ctk.CTkFrame(self, fg_color="transparent")
        self.toast_container.place(relx=0.5, rely=0.95, anchor="s")
    
    def _create_resize_grips(self):
        """Create resize grip frames at window edges using tkinter frames"""
        import tkinter as tk
        grip_size = 6
        
        # Store resize state
        self._resize_data = {"active": False, "edge": None, "start_x": 0, "start_y": 0,
                            "start_width": 0, "start_height": 0, "start_win_x": 0, "start_win_y": 0}
        
        def start_resize(edge):
            def handler(event):
                if self._is_maximized:
                    return
                self._resize_data["active"] = True
                self._resize_data["edge"] = edge
                self._resize_data["start_x"] = event.x_root
                self._resize_data["start_y"] = event.y_root
                self._resize_data["start_width"] = self.winfo_width()
                self._resize_data["start_height"] = self.winfo_height()
                self._resize_data["start_win_x"] = self.winfo_x()
                self._resize_data["start_win_y"] = self.winfo_y()
            return handler
        
        def do_resize(event):
            if not self._resize_data["active"]:
                return
            
            edge = self._resize_data["edge"]
            dx = event.x_root - self._resize_data["start_x"]
            dy = event.y_root - self._resize_data["start_y"]
            
            new_w = self._resize_data["start_width"]
            new_h = self._resize_data["start_height"]
            new_x = self._resize_data["start_win_x"]
            new_y = self._resize_data["start_win_y"]
            
            min_w, min_h = 1000, 700
            
            if "e" in edge:
                new_w = max(min_w, self._resize_data["start_width"] + dx)
            if "w" in edge:
                potential_w = self._resize_data["start_width"] - dx
                if potential_w >= min_w:
                    new_w = potential_w
                    new_x = self._resize_data["start_win_x"] + dx
            if "s" in edge:
                new_h = max(min_h, self._resize_data["start_height"] + dy)
            if "n" in edge:
                potential_h = self._resize_data["start_height"] - dy
                if potential_h >= min_h:
                    new_h = potential_h
                    new_y = self._resize_data["start_win_y"] + dy
            
            self.geometry(f"{int(new_w)}x{int(new_h)}+{int(new_x)}+{int(new_y)}")
        
        def stop_resize(event):
            self._resize_data["active"] = False
        
        # Use native tkinter Frame for resize grips (CTkFrame doesn't support width/height in place)
        bg_color = ThemeColors.BG_DARKEST
        
        # Edge grips
        grips_config = [
            ("n", {"relx": 0, "rely": 0, "relwidth": 1, "height": grip_size}, "sb_v_double_arrow"),
            ("s", {"relx": 0, "rely": 1, "relwidth": 1, "height": grip_size, "anchor": "sw"}, "sb_v_double_arrow"),
            ("e", {"relx": 1, "rely": 0, "relheight": 1, "width": grip_size, "anchor": "ne"}, "sb_h_double_arrow"),
            ("w", {"relx": 0, "rely": 0, "relheight": 1, "width": grip_size}, "sb_h_double_arrow"),
            ("nw", {"relx": 0, "rely": 0, "width": grip_size*2, "height": grip_size*2}, "size_nw_se"),
            ("ne", {"relx": 1, "rely": 0, "width": grip_size*2, "height": grip_size*2, "anchor": "ne"}, "size_ne_sw"),
            ("sw", {"relx": 0, "rely": 1, "width": grip_size*2, "height": grip_size*2, "anchor": "sw"}, "size_ne_sw"),
            ("se", {"relx": 1, "rely": 1, "width": grip_size*2, "height": grip_size*2, "anchor": "se"}, "size_nw_se"),
        ]
        
        for edge, place_props, cursor in grips_config:
            grip = tk.Frame(self, bg=bg_color, cursor=cursor)
            grip.place(**place_props)
            grip.bind("<Button-1>", start_resize(edge))
            grip.bind("<B1-Motion>", do_resize)
            grip.bind("<ButtonRelease-1>", stop_resize)
    
    def _create_header(self):
        """Create top header bar with drag support"""
        self.header = ctk.CTkFrame(
            self.main_container,
            fg_color=ThemeColors.BG_DARK,
            height=64,
            corner_radius=0,
        )
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        
        # Bind drag events to header
        self.header.bind("<Button-1>", self._start_drag)
        self.header.bind("<B1-Motion>", self._on_drag)
        
        header_content = ctk.CTkFrame(self.header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=24, pady=12)
        header_content.bind("<Button-1>", self._start_drag)
        header_content.bind("<B1-Motion>", self._on_drag)
        
        # Logo/Title
        logo_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        logo_frame.pack(side="left")
        logo_frame.bind("<Button-1>", self._start_drag)
        logo_frame.bind("<B1-Motion>", self._on_drag)
        
        logo_icon = ctk.CTkLabel(
            logo_frame, text="▼",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=ThemeColors.ACCENT_PRIMARY,
        )
        logo_icon.pack(side="left", padx=(0, 8))
        logo_icon.bind("<Button-1>", self._start_drag)
        logo_icon.bind("<B1-Motion>", self._on_drag)
        
        title_label = ctk.CTkLabel(
            logo_frame, text=APP_NAME,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
        )
        title_label.pack(side="left")
        title_label.bind("<Button-1>", self._start_drag)
        title_label.bind("<B1-Motion>", self._on_drag)
        
        version_label = ctk.CTkLabel(
            logo_frame, text=f"v{APP_VERSION}",
            font=ctk.CTkFont(size=11),
            text_color=ThemeColors.TEXT_TERTIARY,
        )
        version_label.pack(side="left", padx=(8, 0), pady=(6, 0))
        version_label.bind("<Button-1>", self._start_drag)
        version_label.bind("<B1-Motion>", self._on_drag)
        
        # Right side controls
        controls_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        controls_frame.pack(side="right")
        
        # Close button
        close_btn = ctk.CTkButton(
            controls_frame, text="✕",
            width=48, height=48,
            fg_color="transparent",
            hover_color=ThemeColors.ACCENT_ERROR,
            corner_radius=10,
            font=ctk.CTkFont(size=20, weight="bold"),
            command=self._on_close,
        )
        close_btn.pack(side="right", padx=(4, 0))
        
        # Maximize button
        self.maximize_btn = ctk.CTkButton(
            controls_frame, text="□",
            width=48, height=48,
            fg_color="transparent",
            hover_color=ThemeColors.BG_HOVER,
            corner_radius=10,
            font=ctk.CTkFont(size=18, weight="bold"),
            command=self._toggle_maximize,
        )
        self.maximize_btn.pack(side="right", padx=(4, 0))
        
        # Minimize button
        minimize_btn = ctk.CTkButton(
            controls_frame, text="─",
            width=48, height=48,
            fg_color="transparent",
            hover_color=ThemeColors.BG_HOVER,
            corner_radius=10,
            font=ctk.CTkFont(size=20, weight="bold"),
            command=self._minimize_window,
        )
        minimize_btn.pack(side="right", padx=(4, 0))
        
        # Settings button
        settings_btn = ctk.CTkButton(
            controls_frame, text="⚙",
            width=48, height=48,
            fg_color="transparent",
            hover_color=ThemeColors.BG_HOVER,
            corner_radius=10,
            font=ctk.CTkFont(size=22),
            command=self._toggle_settings,
        )
        settings_btn.pack(side="right", padx=(8, 0))
    
    def _create_sidebar(self):
        """Create left sidebar with input and options"""
        self.sidebar = ctk.CTkFrame(
            self.content_frame,
            fg_color=ThemeColors.BG_DARK,
            width=380,
            corner_radius=0,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        sidebar_content = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        sidebar_content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Download Location Section
        location_section = ctk.CTkFrame(sidebar_content, fg_color="transparent")
        location_section.pack(fill="x", pady=(0, 16))
        
        location_label = ctk.CTkLabel(
            location_section, text="Download Location",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=ThemeColors.TEXT_SECONDARY,
            anchor="w",
        )
        location_label.pack(fill="x", pady=(0, 6))
        
        location_frame = ctk.CTkFrame(location_section, fg_color="transparent")
        location_frame.pack(fill="x")
        
        self.location_entry = ctk.CTkEntry(
            location_frame,
            height=36,
            font=ctk.CTkFont(size=11),
            fg_color=ThemeColors.BG_MEDIUM,
            border_color=ThemeColors.BORDER_SUBTLE,
            border_width=1,
        )
        self.location_entry.insert(0, self.config.download_path)
        self.location_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        
        browse_btn = ctk.CTkButton(
            location_frame, text="📁",
            width=36, height=36,
            fg_color=ThemeColors.BG_MEDIUM,
            hover_color=ThemeColors.BG_HOVER,
            corner_radius=8,
            command=self._browse_download_location,
        )
        browse_btn.pack(side="right")
        
        # Divider
        divider0 = ctk.CTkFrame(sidebar_content, fg_color=ThemeColors.BORDER_SUBTLE, height=1)
        divider0.pack(fill="x", pady=(8, 16))
        
        # URL Input Section
        input_section = ctk.CTkFrame(sidebar_content, fg_color="transparent")
        input_section.pack(fill="x", pady=(0, 20))
        
        input_label = ctk.CTkLabel(
            input_section, text="Enter URL",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
            anchor="w",
        )
        input_label.pack(fill="x", pady=(0, 8))
        
        # URL entry with validation
        self.url_entry = ctk.CTkEntry(
            input_section,
            height=44,
            placeholder_text="Paste YouTube or video URL...",
            font=ctk.CTkFont(size=13),
            fg_color=ThemeColors.BG_MEDIUM,
            border_color=ThemeColors.BORDER_SUBTLE,
            border_width=1,
        )
        self.url_entry.pack(fill="x", pady=(0, 8))
        self.url_entry.bind("<KeyRelease>", self._on_url_change)
        self.url_entry.bind("<Return>", lambda e: self._fetch_info())
        
        # Validation indicator
        self.validation_label = ctk.CTkLabel(
            input_section, text="",
            font=ctk.CTkFont(size=11),
            text_color=ThemeColors.TEXT_TERTIARY,
            anchor="w",
        )
        self.validation_label.pack(fill="x", pady=(0, 12))
        
        # Fetch button frame
        fetch_frame = ctk.CTkFrame(input_section, fg_color="transparent")
        fetch_frame.pack(fill="x")
        
        # Fetch button
        self.fetch_btn = ctk.CTkButton(
            fetch_frame, text="Fetch Info",
            height=48,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=ThemeColors.ACCENT_PRIMARY,
            hover_color=ThemeColors.ACCENT_PRIMARY_HOVER,
            corner_radius=10,
            command=self._fetch_info,
        )
        self.fetch_btn.pack(side="left", fill="x", expand=True)
        
        # Cancel button (hidden by default)
        self.cancel_fetch_btn = ctk.CTkButton(
            fetch_frame, text="✕",
            width=48, height=48,
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color=ThemeColors.ACCENT_ERROR,
            hover_color="#DC2626",
            corner_radius=10,
            command=self._cancel_fetch,
        )
        # Initially hidden
        self._fetch_thread = None
        
        # Divider
        divider = ctk.CTkFrame(sidebar_content, fg_color=ThemeColors.BORDER_SUBTLE, height=1)
        divider.pack(fill="x", pady=20)
        
        # Preview Section
        self.preview_frame = ctk.CTkFrame(sidebar_content, fg_color="transparent")
        self.preview_frame.pack(fill="both", expand=True)
        
        self._show_preview_placeholder()
    
    def _show_preview_placeholder(self):
        """Show placeholder when no video is loaded"""
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        placeholder = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        placeholder.pack(expand=True)
        
        icon = ctk.CTkLabel(
            placeholder, text="🎬",
            font=ctk.CTkFont(size=40),
        )
        icon.pack(pady=(0, 12))
        
        text = ctk.CTkLabel(
            placeholder, text="Enter a URL to preview",
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_TERTIARY,
        )
        text.pack()
    
    def _show_preview(self, media_info):
        """Show video preview with options"""
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        self._current_media_info = media_info
        
        # Thumbnail
        thumb_frame = ctk.CTkFrame(
            self.preview_frame,
            fg_color=ThemeColors.BG_MEDIUM,
            corner_radius=12,
            height=180,
        )
        thumb_frame.pack(fill="x", pady=(0, 12))
        thumb_frame.pack_propagate(False)
        
        self.preview_thumb_label = ctk.CTkLabel(thumb_frame, text="Loading...")
        self.preview_thumb_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Load thumbnail
        if media_info.thumbnail_url:
            self.thumbnail_manager.get_thumbnail(
                media_info.thumbnail_url, (340, 180),
                self._on_preview_thumbnail_loaded,
            )
        
        # Duration badge
        if media_info.duration > 0:
            duration_badge = ctk.CTkLabel(
                thumb_frame, text=media_info.duration_str,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=ThemeColors.BG_DARKEST,
                corner_radius=4,
                text_color=ThemeColors.TEXT_PRIMARY,
            )
            duration_badge.place(relx=0.97, rely=0.92, anchor="se")
        
        # Title
        title_label = ctk.CTkLabel(
            self.preview_frame,
            text=media_info.title[:80] + ("..." if len(media_info.title) > 80 else ""),
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
            wraplength=320,
            justify="left",
            anchor="w",
        )
        title_label.pack(fill="x", pady=(0, 4))
        
        # Channel and stats
        stats_text = media_info.channel
        if media_info.view_count:
            stats_text += f" • {media_info.view_count_str}"
        
        stats_label = ctk.CTkLabel(
            self.preview_frame, text=stats_text,
            font=ctk.CTkFont(size=12),
            text_color=ThemeColors.TEXT_SECONDARY,
            anchor="w",
        )
        stats_label.pack(fill="x", pady=(0, 12))
        
        # Playlist indicator
        if media_info.is_playlist:
            playlist_badge = ctk.CTkLabel(
                self.preview_frame,
                text=f"📋 Playlist with {media_info.playlist_count} videos",
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=ThemeColors.ACCENT_SECONDARY,
                corner_radius=6,
                text_color=ThemeColors.TEXT_PRIMARY,
                padx=12, pady=4,
            )
            playlist_badge.pack(fill="x", pady=(0, 12))
        
        # Download Type Selection
        type_frame = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        type_frame.pack(fill="x", pady=(0, 12))
        
        type_label = ctk.CTkLabel(
            type_frame, text="Download as",
            font=ctk.CTkFont(size=12),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        type_label.pack(side="left")
        
        self.download_type_var = ctk.StringVar(value="video")
        
        video_btn = ctk.CTkRadioButton(
            type_frame, text="Video",
            variable=self.download_type_var, value="video",
            fg_color=ThemeColors.ACCENT_PRIMARY,
            hover_color=ThemeColors.ACCENT_PRIMARY_HOVER,
            command=self._on_type_change,
        )
        video_btn.pack(side="right", padx=(0, 0))
        
        audio_btn = ctk.CTkRadioButton(
            type_frame, text="Audio",
            variable=self.download_type_var, value="audio",
            fg_color=ThemeColors.ACCENT_PRIMARY,
            hover_color=ThemeColors.ACCENT_PRIMARY_HOVER,
            command=self._on_type_change,
        )
        audio_btn.pack(side="right", padx=(0, 16))
        
        # Quality Selection
        quality_frame = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        quality_frame.pack(fill="x", pady=(0, 16))
        
        quality_label = ctk.CTkLabel(
            quality_frame, text="Quality",
            font=ctk.CTkFont(size=12),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        quality_label.pack(side="left")
        
        # Build quality options
        video_qualities = ["Best", "4K", "1440p", "1080p", "720p", "480p", "360p"]
        audio_qualities = ["320kbps", "256kbps", "192kbps", "128kbps"]
        
        self.quality_dropdown = ctk.CTkOptionMenu(
            quality_frame,
            values=video_qualities,
            width=140,
            fg_color=ThemeColors.BG_MEDIUM,
            button_color=ThemeColors.BG_LIGHTER,
            button_hover_color=ThemeColors.ACCENT_PRIMARY,
            dropdown_fg_color=ThemeColors.BG_LIGHT,
        )
        self.quality_dropdown.set(self.config.default_video_quality)
        self.quality_dropdown.pack(side="right")
        
        self._video_qualities = video_qualities
        self._audio_qualities = audio_qualities
        
        # Download Button
        self.download_btn = ctk.CTkButton(
            self.preview_frame,
            text="⬇ Download",
            height=56,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=ThemeColors.ACCENT_SUCCESS,
            hover_color="#34D399",
            corner_radius=12,
            command=self._start_download,
        )
        self.download_btn.pack(fill="x", pady=(12, 0))
    
    def _on_preview_thumbnail_loaded(self, photo):
        """Handle preview thumbnail load"""
        if photo:
            try:
                self.preview_thumb_label.configure(image=photo, text="")
                self.preview_thumb_label._image = photo
            except:
                pass
    
    def _on_type_change(self):
        """Handle download type change"""
        if self.download_type_var.get() == "video":
            self.quality_dropdown.configure(values=self._video_qualities)
            self.quality_dropdown.set(self.config.default_video_quality)
        else:
            self.quality_dropdown.configure(values=self._audio_qualities)
            self.quality_dropdown.set(f"{self.config.default_audio_bitrate}kbps")
    
    def _create_main_content(self):
        """Create main download queue area"""
        main_area = ctk.CTkFrame(self.content_frame, fg_color=ThemeColors.BG_DARKEST)
        main_area.pack(side="left", fill="both", expand=True)
        
        # Queue header
        queue_header = ctk.CTkFrame(main_area, fg_color="transparent", height=60)
        queue_header.pack(fill="x", padx=24, pady=(20, 0))
        queue_header.pack_propagate(False)
        
        header_left = ctk.CTkFrame(queue_header, fg_color="transparent")
        header_left.pack(side="left", fill="y")
        
        queue_title = ctk.CTkLabel(
            header_left, text="Downloads",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
        )
        queue_title.pack(side="left", anchor="w")
        
        self.stats_label = ctk.CTkLabel(
            header_left, text="",
            font=ctk.CTkFont(size=12),
            text_color=ThemeColors.TEXT_TERTIARY,
        )
        self.stats_label.pack(side="left", padx=(12, 0), anchor="w")
        
        # Queue controls
        controls_frame = ctk.CTkFrame(queue_header, fg_color="transparent")
        controls_frame.pack(side="right")
        
        clear_btn = ctk.CTkButton(
            controls_frame, text="Clear Completed",
            width=120, height=36,
            fg_color=ThemeColors.BG_LIGHT,
            hover_color=ThemeColors.BG_HOVER,
            corner_radius=8,
            command=self._clear_completed,
        )
        clear_btn.pack(side="right")
        
        # Scrollable queue area
        self.queue_scroll = ctk.CTkScrollableFrame(
            main_area,
            fg_color="transparent",
            scrollbar_button_color=ThemeColors.BG_LIGHTER,
            scrollbar_button_hover_color=ThemeColors.BG_HOVER,
        )
        self.queue_scroll.pack(fill="both", expand=True, padx=24, pady=16)
        
        # Show empty state initially
        self._update_empty_state()
    
    def _setup_callbacks(self):
        """Setup queue manager callbacks"""
        self.queue.on_item_added = self._on_item_added
        self.queue.on_item_updated = self._on_item_updated
        self.queue.on_item_removed = self._on_item_removed
        self.queue.on_queue_changed = self._on_queue_changed
    
    def _setup_drag_drop(self):
        """Setup drag and drop for URLs"""
        # Note: Full drag-drop requires tkinterdnd2 which adds complexity
        # For now, we support paste via Ctrl+V
        self.bind("<Control-v>", self._on_paste)
    
    def _on_paste(self, event):
        """Handle paste event"""
        try:
            clipboard = self.clipboard_get()
            if clipboard and is_valid_url(clipboard):
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, clipboard)
                self._on_url_change(None)
        except:
            pass
    
    def _on_url_change(self, event):
        """Handle URL input change"""
        url = self.url_entry.get().strip()
        
        if not url:
            self.validation_label.configure(text="", text_color=ThemeColors.TEXT_TERTIARY)
            self.fetch_btn.configure(state="normal")
        elif is_valid_url(url):
            self.validation_label.configure(
                text="✓ Valid URL detected",
                text_color=ThemeColors.ACCENT_SUCCESS
            )
            self.fetch_btn.configure(state="normal")
        else:
            self.validation_label.configure(
                text="Enter a valid video URL",
                text_color=ThemeColors.ACCENT_WARNING
            )
            self.fetch_btn.configure(state="normal")
    
    def _fetch_info(self):
        """Fetch video information"""
        url = self.url_entry.get().strip()
        
        if not url:
            self._show_toast("Please enter a URL", "warning")
            return
        
        if not is_valid_url(url):
            self._show_toast("Invalid URL format", "error")
            return
        
        # Update UI - show cancel button
        self.fetch_btn.configure(text="Fetching...", state="disabled")
        self.cancel_fetch_btn.pack(side="left", padx=(8, 0))
        self._fetch_cancelled = False
        
        # Show loading in preview
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        loading_frame = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        loading_frame.pack(expand=True)
        
        loading_label = ctk.CTkLabel(
            loading_frame, text="⟳ Fetching video info...",
            font=ctk.CTkFont(size=14),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        loading_label.pack(pady=(0, 8))
        
        hint_label = ctk.CTkLabel(
            loading_frame, text="This may take a moment",
            font=ctk.CTkFont(size=11),
            text_color=ThemeColors.TEXT_TERTIARY,
        )
        hint_label.pack()
        
        # Fetch info
        self._fetch_thread = self.engine.fetch_media_info(url, self._on_info_fetched)
    
    def _cancel_fetch(self):
        """Cancel the current fetch operation"""
        self._fetch_cancelled = True
        self.fetch_btn.configure(text="Fetch Info", state="normal")
        self.cancel_fetch_btn.pack_forget()
        self._show_preview_placeholder()
        self._show_toast("Fetch cancelled", "info")
    
    def _on_info_fetched(self, media_info, error):
        """Handle fetched media info"""
        # Schedule UI update on main thread
        self.after(0, lambda: self._update_after_fetch(media_info, error))
    
    def _update_after_fetch(self, media_info, error):
        """Update UI after fetch (on main thread)"""
        # Hide cancel button
        self.cancel_fetch_btn.pack_forget()
        self.fetch_btn.configure(text="Fetch Info", state="normal")
        
        # If cancelled, ignore result
        if getattr(self, '_fetch_cancelled', False):
            return
        
        if error:
            self._show_toast(error, "error")
            self._show_preview_placeholder()
            return
        
        if media_info:
            self._show_preview(media_info)
            self._show_toast("Video info loaded", "success")
    
    def _start_download(self):
        """Start download for current video"""
        if not self._current_media_info:
            return
        
        media_info = self._current_media_info
        
        # Create download item
        download_type = DownloadType.VIDEO if self.download_type_var.get() == "video" else DownloadType.AUDIO
        quality = self.quality_dropdown.get()
        
        item = DownloadItem(
            id=str(uuid.uuid4()),
            url=media_info.url,
            title=media_info.title,
            thumbnail_url=media_info.thumbnail_url,
            download_type=download_type,
            quality=quality,
            media_info=media_info,
        )
        
        # Add to queue
        if self.queue.add(item):
            self._show_toast("Added to download queue", "success")
            self.url_entry.delete(0, "end")
            self._show_preview_placeholder()
            self._current_media_info = None
        else:
            self._show_toast("This URL is already in the queue", "warning")
    
    def _on_item_added(self, item: DownloadItem):
        """Handle new item added to queue"""
        self.after(0, lambda: self._create_download_card(item))
    
    def _on_item_updated(self, item: DownloadItem):
        """Handle item update"""
        self.after(0, lambda: self._update_download_card(item))
    
    def _on_item_removed(self, item: DownloadItem):
        """Handle item removal"""
        self.after(0, lambda: self._remove_download_card(item.id))
    
    def _on_queue_changed(self):
        """Handle queue state change"""
        self.after(0, self._update_stats)
        self.after(0, self._update_empty_state)
    
    def _create_download_card(self, item: DownloadItem):
        """Create download card widget"""
        self._update_empty_state()
        
        card = DownloadCard(
            self.queue_scroll,
            item,
            self.thumbnail_manager,
            on_pause=self.queue.pause,
            on_resume=self.queue.resume,
            on_cancel=self.queue.cancel,
            on_remove=self.queue.remove,
            on_open_folder=self._open_folder,
            on_play=self._play_file,
        )
        card.pack(fill="x", pady=(0, 8))
        
        self._download_cards[item.id] = card
        self._update_stats()
    
    def _update_download_card(self, item: DownloadItem):
        """Update existing download card"""
        if item.id in self._download_cards:
            try:
                self._download_cards[item.id].update_item(item)
            except TclError:
                pass
    
    def _remove_download_card(self, item_id: str):
        """Remove download card"""
        if item_id in self._download_cards:
            try:
                self._download_cards[item_id].destroy()
            except:
                pass
            del self._download_cards[item_id]
        
        self._update_empty_state()
        self._update_stats()
    
    def _update_empty_state(self):
        """Show/hide empty state"""
        items = self.queue.get_all_items()
        
        # Remove existing empty state if any
        for widget in self.queue_scroll.winfo_children():
            if isinstance(widget, EmptyState):
                widget.destroy()
        
        if not items:
            empty = EmptyState(
                self.queue_scroll,
                title="No downloads yet",
                subtitle="Add a URL to start downloading",
                icon="📥",
            )
            empty.pack(fill="both", expand=True)
    
    def _update_stats(self):
        """Update queue statistics"""
        stats = self.queue.get_stats()
        
        parts = []
        if stats["active"]:
            parts.append(f"{stats['active']} active")
        if stats["queued"]:
            parts.append(f"{stats['queued']} queued")
        if stats["completed"]:
            parts.append(f"{stats['completed']} complete")
        if stats["failed"]:
            parts.append(f"{stats['failed']} failed")
        
        self.stats_label.configure(text=" • ".join(parts) if parts else "")
    
    def _clear_completed(self):
        """Clear completed downloads"""
        # Remove cards for completed items
        completed_ids = [
            item.id for item in self.queue.completed
            if item.status in [DownloadStatus.COMPLETE, DownloadStatus.ERROR, DownloadStatus.CANCELLED]
        ]
        
        for item_id in completed_ids:
            self._remove_download_card(item_id)
        
        self.queue.clear_completed()
        self._show_toast("Cleared completed downloads", "info")
    
    def _open_folder(self, item: DownloadItem):
        """Open folder containing downloaded file"""
        if item.output_path:
            folder = Path(item.output_path).parent
            if folder.exists():
                if sys.platform == 'win32':
                    os.startfile(folder)
                elif sys.platform == 'darwin':
                    subprocess.run(['open', folder])
                else:
                    subprocess.run(['xdg-open', folder])
    
    def _toggle_settings(self):
        """Toggle settings panel"""
        if self._settings_visible:
            self._hide_settings()
        else:
            self._show_settings()
    
    def _show_settings(self):
        """Show settings panel"""
        self._settings_visible = True
        
        self.settings_panel = SettingsPanel(
            self,
            self.config,
            on_save=self._on_settings_saved,
            on_close=self._hide_settings,
        )
        self.settings_panel.place(relx=1, rely=0, relwidth=0.35, relheight=1, anchor="ne")
    
    def _hide_settings(self):
        """Hide settings panel"""
        self._settings_visible = False
        if hasattr(self, 'settings_panel'):
            self.settings_panel.destroy()
    
    def _on_settings_saved(self):
        """Handle settings save"""
        self._show_toast("Settings saved", "success")
        self._setup_theme()
        self._refresh_theme_colors()
        self._hide_settings()
    
    def _refresh_theme_colors(self):
        """Refresh all UI components with new theme colors"""
        # Update header
        if hasattr(self, 'header'):
            self.header.configure(fg_color=ThemeColors.BG_DARK)
        
        # Update sidebar
        if hasattr(self, 'sidebar'):
            self.sidebar.configure(fg_color=ThemeColors.BG_DARK)
        
        # Update fetch button
        if hasattr(self, 'fetch_btn'):
            self.fetch_btn.configure(
                fg_color=ThemeColors.ACCENT_PRIMARY,
                hover_color=ThemeColors.ACCENT_PRIMARY_HOVER
            )
        
        # Update download button if visible
        if hasattr(self, 'download_btn'):
            self.download_btn.configure(
                fg_color=ThemeColors.ACCENT_SUCCESS,
                hover_color="#34D399"
            )
        
        # Update quality dropdown if visible
        if hasattr(self, 'quality_dropdown'):
            self.quality_dropdown.configure(
                button_hover_color=ThemeColors.ACCENT_PRIMARY
            )
        
        # Update download cards
        for card in self._download_cards.values():
            try:
                card.configure(
                    fg_color=ThemeColors.BG_MEDIUM,
                    border_color=ThemeColors.BORDER_SUBTLE
                )
                card.progress_bar.set_color(ThemeColors.ACCENT_PRIMARY)
            except:
                pass
    
    def _show_toast(self, message: str, toast_type: str = "info"):
        """Show toast notification"""
        # Remove old toasts
        for widget in self.toast_container.winfo_children():
            widget.destroy()
        
        toast = ToastNotification(self.toast_container, message, toast_type)
        toast.pack()
    
    def _check_ffmpeg_status(self):
        """Check FFmpeg on startup"""
        available, _ = check_ffmpeg()
        if not available:
            self.after(1000, lambda: self._show_toast(
                "FFmpeg not found. Some features may not work.",
                "warning"
            ))
    
    def _start_drag(self, event):
        """Start window drag"""
        # If maximized, restore window first
        if self._is_maximized:
            # Calculate relative position in the header
            header_width = self.header.winfo_width()
            relative_x = event.x / header_width if header_width > 0 else 0.5
            
            # Restore window
            old_width = self.winfo_width()
            if self._restore_geometry:
                self.geometry(self._restore_geometry)
            self._is_maximized = False
            self.maximize_btn.configure(text="□")
            
            # Update position to follow mouse
            self.update_idletasks()
            new_width = self.winfo_width()
            new_x = event.x_root - int(new_width * relative_x)
            new_y = event.y_root - 32  # Keep near the top of header
            self.geometry(f"+{new_x}+{new_y}")
            
            self._drag_start_x = event.x_root - new_x
            self._drag_start_y = event.y_root - new_y
        else:
            self._drag_start_x = event.x_root - self.winfo_x()
            self._drag_start_y = event.y_root - self.winfo_y()
    
    def _on_drag(self, event):
        """Handle window drag"""
        if self._is_maximized:
            return
        x = event.x_root - self._drag_start_x
        y = event.y_root - self._drag_start_y
        self.geometry(f"+{x}+{y}")
    
    def _fix_taskbar_visibility(self):
        """Fix taskbar visibility for borderless window on Windows"""
        try:
            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080
            
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = style & ~WS_EX_TOOLWINDOW
            style = style | WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
            
            # Force window to update
            self.withdraw()
            self.after(10, self.deiconify)
        except Exception as e:
            pass
    
    def _minimize_window(self):
        """Minimize window"""
        self.overrideredirect(False)
        self.iconify()
        self.after(100, lambda: self.bind("<Map>", self._on_deiconify))
    
    def _on_deiconify(self, event):
        """Restore window after minimize"""
        self.unbind("<Map>")
        self.overrideredirect(True)
        # Re-apply taskbar fix
        if sys.platform == 'win32':
            self.after(10, self._fix_taskbar_visibility)
    
    def _toggle_maximize(self):
        """Toggle between maximized and normal window state"""
        if self._is_maximized:
            # Restore to previous size
            if self._restore_geometry:
                self.geometry(self._restore_geometry)
            self._is_maximized = False
            self.maximize_btn.configure(text="□")
        else:
            # Save current geometry and maximize
            self._restore_geometry = self.geometry()
            screen_width = self.winfo_screenwidth()
            screen_height = self.winfo_screenheight()
            self.geometry(f"{screen_width}x{screen_height}+0+0")
            self._is_maximized = True
            self.maximize_btn.configure(text="❐")
    
    def _browse_download_location(self):
        """Browse for download location"""
        folder = filedialog.askdirectory(initialdir=self.config.download_path)
        if folder:
            self.location_entry.delete(0, "end")
            self.location_entry.insert(0, folder)
            self.config.download_path = folder
            self.config.save()
            self._show_toast("Download location updated", "success")
    
    def _play_file(self, item):
        """Play downloaded file"""
        if item.output_path and Path(item.output_path).exists():
            if sys.platform == 'win32':
                os.startfile(item.output_path)
            elif sys.platform == 'darwin':
                subprocess.run(['open', item.output_path])
            else:
                subprocess.run(['xdg-open', item.output_path])
    
    def _on_close(self):
        """Handle window close"""
        # Save window geometry
        self.config.window_width = self.winfo_width()
        self.config.window_height = self.winfo_height()
        self.config.save()
        
        self.destroy()
