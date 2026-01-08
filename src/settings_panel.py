"""
GrabYT - Settings Panel
Modern settings interface with categorized options
"""

import customtkinter as ctk
from tkinter import filedialog
from typing import Callable

from .constants import ThemeColors, AccentThemes
from .config import AppConfig
from .utils import check_ffmpeg


class SettingsPanel(ctk.CTkFrame):
    """Settings panel with categorized options"""
    
    def __init__(self, master, config: AppConfig, on_save: Callable, on_close: Callable, **kwargs):
        super().__init__(master, **kwargs)
        
        self.config = config
        self.on_save = on_save
        self.on_close = on_close
        
        self.configure(fg_color=ThemeColors.BG_DARK)
        self._setup_ui()
    
    def _setup_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=ThemeColors.BG_MEDIUM, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=24, pady=12)
        
        title = ctk.CTkLabel(
            header_content, text="Settings",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
        )
        title.pack(side="left")
        
        close_btn = ctk.CTkButton(
            header_content, text="✕", width=36, height=36,
            fg_color="transparent", hover_color=ThemeColors.BG_HOVER,
            corner_radius=8, command=self.on_close,
        )
        close_btn.pack(side="right")
        
        # Scrollable content
        self.scroll_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=ThemeColors.BG_LIGHTER,
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=24, pady=16)
        
        # Download Location Section
        self._create_section("Download Location", [
            self._create_path_setting(
                "Default download folder",
                "download_path",
                self.config.download_path,
            ),
        ])
        
        # Quality Preferences Section
        self._create_section("Quality Preferences", [
            self._create_dropdown_setting(
                "Default video quality",
                "default_video_quality",
                ["Best", "4K", "1440p", "1080p", "720p", "480p", "360p"],
                self.config.default_video_quality,
            ),
            self._create_dropdown_setting(
                "Default audio format",
                "default_audio_format",
                ["mp3", "m4a", "opus", "wav", "flac"],
                self.config.default_audio_format,
            ),
            self._create_dropdown_setting(
                "Audio bitrate",
                "default_audio_bitrate",
                ["320", "256", "192", "128", "96"],
                self.config.default_audio_bitrate,
            ),
        ])
        
        # Download Behavior Section
        self._create_section("Download Behavior", [
            self._create_dropdown_setting(
                "Max concurrent downloads",
                "max_concurrent_downloads",
                ["1", "2", "3", "4", "5"],
                str(self.config.max_concurrent_downloads),
            ),
            self._create_switch_setting(
                "Auto-start downloads",
                "auto_start_downloads",
                self.config.auto_start_downloads,
            ),
            self._create_switch_setting(
                "Show notifications",
                "show_notifications",
                self.config.show_notifications,
            ),
        ])
        
        # File Organization Section
        self._create_section("File Organization", [
            self._create_switch_setting(
                "Organize by channel",
                "organize_by_channel",
                self.config.organize_by_channel,
            ),
            self._create_switch_setting(
                "Organize by playlist",
                "organize_by_playlist",
                self.config.organize_by_playlist,
            ),
            self._create_entry_setting(
                "Filename template",
                "filename_template",
                self.config.filename_template,
            ),
        ])
        
        # Embedding Options Section
        self._create_section("Embedding Options", [
            self._create_switch_setting(
                "Embed thumbnail",
                "embed_thumbnail",
                self.config.embed_thumbnail,
            ),
            self._create_switch_setting(
                "Embed metadata",
                "embed_metadata",
                self.config.embed_metadata,
            ),
            self._create_switch_setting(
                "Embed chapters",
                "embed_chapters",
                self.config.embed_chapters,
            ),
        ])
        
        # Subtitles Section
        self._create_section("Subtitles", [
            self._create_switch_setting(
                "Download subtitles",
                "download_subtitles",
                self.config.download_subtitles,
            ),
            self._create_switch_setting(
                "Include auto-generated",
                "auto_generated_subs",
                self.config.auto_generated_subs,
            ),
            self._create_entry_setting(
                "Subtitle languages (comma-separated)",
                "subtitle_languages",
                ",".join(self.config.subtitle_languages),
            ),
        ])
        
        # Appearance Section
        self._create_section("Appearance", [
            self._create_accent_color_setting(),
        ])
        
        # FFmpeg Section
        ffmpeg_available, ffmpeg_version = check_ffmpeg()
        ffmpeg_status = f"✓ {ffmpeg_version[:40]}" if ffmpeg_available else "⚠ Not found"
        self._create_section("FFmpeg", [
            self._create_info_setting("Status", ffmpeg_status),
            self._create_path_setting(
                "Custom FFmpeg path (optional)",
                "ffmpeg_path",
                self.config.ffmpeg_path,
            ),
        ])
        
        # Save button
        save_frame = ctk.CTkFrame(self, fg_color=ThemeColors.BG_MEDIUM, height=70)
        save_frame.pack(fill="x", side="bottom")
        save_frame.pack_propagate(False)
        
        save_btn = ctk.CTkButton(
            save_frame, text="Save Settings",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=ThemeColors.ACCENT_PRIMARY,
            hover_color=ThemeColors.ACCENT_PRIMARY_HOVER,
            height=44, corner_radius=10,
            command=self._save_settings,
        )
        save_btn.pack(pady=13, padx=24, fill="x")
    
    def _create_section(self, title: str, widgets):
        """Create a settings section"""
        section = ctk.CTkFrame(self.scroll_frame, fg_color=ThemeColors.BG_MEDIUM, corner_radius=12)
        section.pack(fill="x", pady=(0, 16))
        
        title_label = ctk.CTkLabel(
            section, text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
        )
        title_label.pack(anchor="w", padx=16, pady=(16, 12))
        
        for widget_frame in widgets:
            widget_frame.pack(fill="x", padx=16, pady=(0, 12))
    
    def _create_switch_setting(self, label: str, key: str, value: bool):
        """Create a switch setting"""
        frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        
        label_widget = ctk.CTkLabel(
            frame, text=label,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        label_widget.pack(side="left")
        
        switch = ctk.CTkSwitch(
            frame, text="", width=48,
            fg_color=ThemeColors.BG_LIGHTER,
            progress_color=ThemeColors.ACCENT_PRIMARY,
        )
        switch.pack(side="right")
        if value:
            switch.select()
        
        switch._key = key
        if not hasattr(self, '_widgets'):
            self._widgets = {}
        self._widgets[key] = switch
        
        return frame
    
    def _create_dropdown_setting(self, label: str, key: str, options: list, value: str):
        """Create a dropdown setting"""
        frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        
        label_widget = ctk.CTkLabel(
            frame, text=label,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        label_widget.pack(side="left")
        
        dropdown = ctk.CTkOptionMenu(
            frame, values=options, width=140,
            fg_color=ThemeColors.BG_LIGHTER,
            button_color=ThemeColors.BG_HOVER,
            button_hover_color=ThemeColors.ACCENT_PRIMARY,
            dropdown_fg_color=ThemeColors.BG_LIGHT,
        )
        dropdown.set(value)
        dropdown.pack(side="right")
        
        if not hasattr(self, '_widgets'):
            self._widgets = {}
        self._widgets[key] = dropdown
        
        return frame
    
    def _create_entry_setting(self, label: str, key: str, value: str):
        """Create a text entry setting"""
        frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        
        label_widget = ctk.CTkLabel(
            frame, text=label,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        label_widget.pack(anchor="w", pady=(0, 6))
        
        entry = ctk.CTkEntry(
            frame, height=36,
            fg_color=ThemeColors.BG_LIGHTER,
            border_color=ThemeColors.BORDER_SUBTLE,
            border_width=1,
        )
        entry.insert(0, value)
        entry.pack(fill="x")
        
        if not hasattr(self, '_widgets'):
            self._widgets = {}
        self._widgets[key] = entry
        
        return frame
    
    def _create_path_setting(self, label: str, key: str, value: str):
        """Create a path selection setting"""
        frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        
        label_widget = ctk.CTkLabel(
            frame, text=label,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        label_widget.pack(anchor="w", pady=(0, 6))
        
        path_frame = ctk.CTkFrame(frame, fg_color="transparent")
        path_frame.pack(fill="x")
        
        entry = ctk.CTkEntry(
            path_frame, height=36,
            fg_color=ThemeColors.BG_LIGHTER,
            border_color=ThemeColors.BORDER_SUBTLE,
            border_width=1,
        )
        entry.insert(0, value)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        
        browse_btn = ctk.CTkButton(
            path_frame, text="Browse", width=80, height=36,
            fg_color=ThemeColors.BG_LIGHTER,
            hover_color=ThemeColors.BG_HOVER,
            command=lambda: self._browse_folder(entry),
        )
        browse_btn.pack(side="right")
        
        if not hasattr(self, '_widgets'):
            self._widgets = {}
        self._widgets[key] = entry
        
        return frame
    
    def _create_info_setting(self, label: str, value: str):
        """Create an info display setting"""
        frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        
        label_widget = ctk.CTkLabel(
            frame, text=label,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        label_widget.pack(side="left")
        
        value_widget = ctk.CTkLabel(
            frame, text=value,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_PRIMARY if "✓" in value else ThemeColors.ACCENT_WARNING,
        )
        value_widget.pack(side="right")
        
        return frame
    
    def _create_accent_color_setting(self):
        """Create accent color selection"""
        frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        
        label_widget = ctk.CTkLabel(
            frame, text="Accent color",
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        label_widget.pack(anchor="w", pady=(0, 8))
        
        colors_frame = ctk.CTkFrame(frame, fg_color="transparent")
        colors_frame.pack(fill="x")
        
        self._accent_var = ctk.StringVar(value=self.config.accent_color)
        
        for name, colors in AccentThemes.THEMES.items():
            btn = ctk.CTkButton(
                colors_frame, text="", width=32, height=32,
                fg_color=colors["primary"],
                hover_color=colors["hover"],
                corner_radius=8,
                command=lambda n=name: self._select_accent(n),
            )
            btn.pack(side="left", padx=(0, 8))
        
        return frame
    
    def _select_accent(self, name: str):
        self._accent_var.set(name)
    
    def _browse_folder(self, entry):
        """Browse for folder"""
        folder = filedialog.askdirectory()
        if folder:
            entry.delete(0, "end")
            entry.insert(0, folder)
    
    def _save_settings(self):
        """Save all settings"""
        if hasattr(self, '_widgets'):
            for key, widget in self._widgets.items():
                if isinstance(widget, ctk.CTkSwitch):
                    value = widget.get() == 1
                    setattr(self.config, key, value)
                elif isinstance(widget, ctk.CTkOptionMenu):
                    value = widget.get()
                    if key == "max_concurrent_downloads":
                        value = int(value)
                    setattr(self.config, key, value)
                elif isinstance(widget, ctk.CTkEntry):
                    value = widget.get()
                    if key == "subtitle_languages":
                        value = [l.strip() for l in value.split(",")]
                    setattr(self.config, key, value)
        
        if hasattr(self, '_accent_var'):
            self.config.accent_color = self._accent_var.get()
        
        self.config.save()
        self.on_save()
