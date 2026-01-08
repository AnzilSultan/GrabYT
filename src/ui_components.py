"""
GrabYT - UI Components
Reusable UI elements with modern styling
"""

import customtkinter as ctk
from typing import Callable, Optional

from .constants import ThemeColors
from .models import DownloadItem, DownloadStatus
from .thumbnail_manager import ThumbnailManager


class ProgressBar(ctk.CTkFrame):
    """Custom animated progress bar"""
    
    def __init__(self, master, height: int = 6, **kwargs):
        super().__init__(master, height=height, **kwargs)
        self.configure(fg_color=ThemeColors.BG_LIGHTER, corner_radius=3)
        
        self._progress = 0.0
        self._bar = ctk.CTkFrame(
            self,
            height=height,
            fg_color=ThemeColors.ACCENT_PRIMARY,
            corner_radius=3,
        )
        self._bar.place(relx=0, rely=0, relheight=1, relwidth=0)
    
    def set(self, value: float):
        self._progress = max(0, min(100, value))
        self._bar.place(relx=0, rely=0, relheight=1, relwidth=self._progress / 100)
    
    def get(self) -> float:
        return self._progress
    
    def set_color(self, color: str):
        self._bar.configure(fg_color=color)


class ToastNotification(ctk.CTkFrame):
    """Toast notification component"""
    
    def __init__(self, master, message: str, toast_type: str = "info", duration: int = 3000):
        super().__init__(master)
        
        colors = {
            "success": ThemeColors.ACCENT_SUCCESS,
            "error": ThemeColors.ACCENT_ERROR,
            "warning": ThemeColors.ACCENT_WARNING,
            "info": ThemeColors.ACCENT_INFO,
        }
        
        self.configure(fg_color=ThemeColors.BG_LIGHT, corner_radius=12)
        
        accent_bar = ctk.CTkFrame(
            self, width=4, height=40,
            fg_color=colors.get(toast_type, ThemeColors.ACCENT_INFO),
            corner_radius=2,
        )
        accent_bar.pack(side="left", padx=(12, 8), pady=12)
        
        icons = {"success": "✓", "error": "✕", "warning": "⚠", "info": "ℹ"}
        icon_label = ctk.CTkLabel(
            self, text=icons.get(toast_type, "ℹ"),
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=colors.get(toast_type, ThemeColors.ACCENT_INFO),
        )
        icon_label.pack(side="left", padx=(0, 8))
        
        msg_label = ctk.CTkLabel(
            self, text=message,
            font=ctk.CTkFont(size=13),
            text_color=ThemeColors.TEXT_PRIMARY,
        )
        msg_label.pack(side="left", padx=(0, 16), pady=12)
        
        self.after(duration, self.dismiss)
    
    def dismiss(self):
        try:
            self.destroy()
        except:
            pass


class DownloadCard(ctk.CTkFrame):
    """Individual download item card"""
    
    def __init__(
        self, master, item: DownloadItem,
        thumbnail_manager: ThumbnailManager,
        on_pause: Callable, on_resume: Callable,
        on_cancel: Callable, on_remove: Callable,
        on_open_folder: Callable, on_play: Callable = None, **kwargs
    ):
        super().__init__(master, **kwargs)
        
        self.item = item
        self.thumbnail_manager = thumbnail_manager
        self.on_pause = on_pause
        self.on_resume = on_resume
        self.on_cancel = on_cancel
        self.on_remove = on_remove
        self.on_open_folder = on_open_folder
        self.on_play = on_play
        
        self.configure(
            fg_color=ThemeColors.BG_MEDIUM,
            corner_radius=12,
            border_width=1,
            border_color=ThemeColors.BORDER_SUBTLE,
        )
        
        self._setup_ui()
        self._load_thumbnail()
    
    def _setup_ui(self):
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=16, pady=12)
        
        # Thumbnail
        self.thumbnail_frame = ctk.CTkFrame(
            container, width=160, height=90,
            fg_color=ThemeColors.BG_LIGHTER, corner_radius=8,
        )
        self.thumbnail_frame.pack(side="left", padx=(0, 16))
        self.thumbnail_frame.pack_propagate(False)
        
        self.thumbnail_label = ctk.CTkLabel(self.thumbnail_frame, text="", image=None)
        self.thumbnail_label.place(relx=0.5, rely=0.5, anchor="center")
        
        if self.item.media_info and self.item.media_info.duration > 0:
            duration_badge = ctk.CTkLabel(
                self.thumbnail_frame,
                text=self.item.media_info.duration_str,
                font=ctk.CTkFont(size=10, weight="bold"),
                fg_color=ThemeColors.BG_DARKEST,
                corner_radius=4,
                text_color=ThemeColors.TEXT_PRIMARY,
            )
            duration_badge.place(relx=0.95, rely=0.9, anchor="se")
        
        # Info section
        info_frame = ctk.CTkFrame(container, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True)
        
        title_text = self.item.title[:60] + ("..." if len(self.item.title) > 60 else "")
        self.title_label = ctk.CTkLabel(
            info_frame, text=title_text,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY, anchor="w",
        )
        self.title_label.pack(fill="x", pady=(0, 4))
        
        channel_text = self.item.media_info.channel if self.item.media_info else ""
        self.channel_label = ctk.CTkLabel(
            info_frame, text=channel_text,
            font=ctk.CTkFont(size=12),
            text_color=ThemeColors.TEXT_SECONDARY, anchor="w",
        )
        self.channel_label.pack(fill="x", pady=(0, 8))
        
        # Progress
        progress_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(0, 4))
        
        self.progress_bar = ProgressBar(progress_frame, height=6)
        self.progress_bar.pack(fill="x", pady=(0, 6))
        
        status_row = ctk.CTkFrame(info_frame, fg_color="transparent")
        status_row.pack(fill="x")
        
        self.status_label = ctk.CTkLabel(
            status_row, text="",
            font=ctk.CTkFont(size=11),
            text_color=ThemeColors.TEXT_SECONDARY, anchor="w",
        )
        self.status_label.pack(side="left")
        
        self.stats_label = ctk.CTkLabel(
            status_row, text="",
            font=ctk.CTkFont(size=11),
            text_color=ThemeColors.TEXT_TERTIARY, anchor="e",
        )
        self.stats_label.pack(side="right")
        
        # Actions
        actions_frame = ctk.CTkFrame(container, fg_color="transparent")
        actions_frame.pack(side="right", padx=(16, 0))
        
        quality_badge = ctk.CTkLabel(
            actions_frame, text=self.item.quality,
            font=ctk.CTkFont(size=10, weight="bold"),
            fg_color=ThemeColors.BG_LIGHTER, corner_radius=4,
            text_color=ThemeColors.ACCENT_PRIMARY, padx=8, pady=2,
        )
        quality_badge.pack(pady=(0, 8))
        
        self.buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        self.buttons_frame.pack()
        
        self._update_buttons()
        self.update_status()
    
    def _load_thumbnail(self):
        if self.item.thumbnail_url:
            self.thumbnail_manager.get_thumbnail(
                self.item.thumbnail_url, (160, 90),
                self._on_thumbnail_loaded,
            )
    
    def _on_thumbnail_loaded(self, photo):
        if photo:
            try:
                self.thumbnail_label.configure(image=photo)
                self.thumbnail_label._image = photo
            except:
                pass
    
    def _update_buttons(self):
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
        
        status = self.item.status
        btn_size = 40
        
        if status == DownloadStatus.DOWNLOADING:
            pause_btn = ctk.CTkButton(
                self.buttons_frame, text="⏸", width=btn_size, height=btn_size,
                fg_color=ThemeColors.BG_LIGHTER, hover_color=ThemeColors.BG_HOVER,
                corner_radius=8, command=lambda: self.on_pause(self.item.id),
            )
            pause_btn.pack(side="left", padx=2)
            
            cancel_btn = ctk.CTkButton(
                self.buttons_frame, text="✕", width=btn_size, height=btn_size,
                fg_color=ThemeColors.BG_LIGHTER, hover_color=ThemeColors.ACCENT_ERROR,
                corner_radius=8, command=lambda: self.on_cancel(self.item.id),
            )
            cancel_btn.pack(side="left", padx=2)
            
        elif status == DownloadStatus.PAUSED:
            resume_btn = ctk.CTkButton(
                self.buttons_frame, text="▶", width=btn_size, height=btn_size,
                fg_color=ThemeColors.ACCENT_PRIMARY, hover_color=ThemeColors.ACCENT_PRIMARY_HOVER,
                corner_radius=8, command=lambda: self.on_resume(self.item.id),
            )
            resume_btn.pack(side="left", padx=2)
            
            cancel_btn = ctk.CTkButton(
                self.buttons_frame, text="✕", width=btn_size, height=btn_size,
                fg_color=ThemeColors.BG_LIGHTER, hover_color=ThemeColors.ACCENT_ERROR,
                corner_radius=8, command=lambda: self.on_cancel(self.item.id),
            )
            cancel_btn.pack(side="left", padx=2)
            
        elif status == DownloadStatus.PENDING:
            remove_btn = ctk.CTkButton(
                self.buttons_frame, text="✕", width=btn_size, height=btn_size,
                fg_color=ThemeColors.BG_LIGHTER, hover_color=ThemeColors.ACCENT_ERROR,
                corner_radius=8, command=lambda: self.on_remove(self.item.id),
            )
            remove_btn.pack(side="left", padx=2)
            
        elif status == DownloadStatus.COMPLETE:
            # Play button
            if self.on_play:
                play_btn = ctk.CTkButton(
                    self.buttons_frame, text="▶", width=btn_size, height=btn_size,
                    fg_color=ThemeColors.ACCENT_PRIMARY, hover_color=ThemeColors.ACCENT_PRIMARY_HOVER,
                    corner_radius=8, command=lambda: self.on_play(self.item),
                )
                play_btn.pack(side="left", padx=2)
            
            # Open folder button
            open_btn = ctk.CTkButton(
                self.buttons_frame, text="📂", width=btn_size, height=btn_size,
                fg_color=ThemeColors.ACCENT_SUCCESS, hover_color="#34D399",
                corner_radius=8, command=lambda: self.on_open_folder(self.item),
            )
            open_btn.pack(side="left", padx=2)
            
            remove_btn = ctk.CTkButton(
                self.buttons_frame, text="✕", width=btn_size, height=btn_size,
                fg_color=ThemeColors.BG_LIGHTER, hover_color=ThemeColors.ACCENT_ERROR,
                corner_radius=8, command=lambda: self.on_remove(self.item.id),
            )
            remove_btn.pack(side="left", padx=2)
            
        elif status == DownloadStatus.ERROR:
            remove_btn = ctk.CTkButton(
                self.buttons_frame, text="✕", width=btn_size, height=btn_size,
                fg_color=ThemeColors.BG_LIGHTER, hover_color=ThemeColors.ACCENT_ERROR,
                corner_radius=8, command=lambda: self.on_remove(self.item.id),
            )
            remove_btn.pack(side="left", padx=2)
        else:
            spinner_label = ctk.CTkLabel(
                self.buttons_frame, text="⟳",
                font=ctk.CTkFont(size=16),
                text_color=ThemeColors.ACCENT_PRIMARY,
            )
            spinner_label.pack(padx=8)
    
    def update_status(self):
        status = self.item.status
        self.progress_bar.set(self.item.progress)
        
        status_texts = {
            DownloadStatus.PENDING: ("Queued", ThemeColors.STATUS_PENDING),
            DownloadStatus.FETCHING_INFO: ("Fetching info...", ThemeColors.STATUS_DOWNLOADING),
            DownloadStatus.DOWNLOADING: ("Downloading", ThemeColors.STATUS_DOWNLOADING),
            DownloadStatus.PROCESSING: ("Processing...", ThemeColors.STATUS_PROCESSING),
            DownloadStatus.MERGING: ("Merging audio/video...", ThemeColors.STATUS_PROCESSING),
            DownloadStatus.COMPLETE: ("Complete", ThemeColors.STATUS_COMPLETE),
            DownloadStatus.ERROR: ("Error", ThemeColors.STATUS_ERROR),
            DownloadStatus.PAUSED: ("Paused", ThemeColors.STATUS_PAUSED),
            DownloadStatus.CANCELLED: ("Cancelled", ThemeColors.STATUS_ERROR),
        }
        
        text, color = status_texts.get(status, ("Unknown", ThemeColors.TEXT_SECONDARY))
        
        if status == DownloadStatus.DOWNLOADING:
            text = f"Downloading {self.item.progress:.1f}%"
        elif status == DownloadStatus.ERROR:
            text = f"Error: {self.item.error_message[:50]}"
        
        self.status_label.configure(text=text, text_color=color)
        
        stats_parts = []
        if self.item.speed:
            stats_parts.append(self.item.speed)
        if self.item.eta:
            stats_parts.append(f"ETA: {self.item.eta}")
        if self.item.downloaded and self.item.filesize:
            stats_parts.append(f"{self.item.downloaded} / {self.item.filesize}")
        
        self.stats_label.configure(text=" • ".join(stats_parts))
        
        bar_colors = {
            DownloadStatus.DOWNLOADING: ThemeColors.ACCENT_PRIMARY,
            DownloadStatus.PROCESSING: ThemeColors.ACCENT_SECONDARY,
            DownloadStatus.MERGING: ThemeColors.ACCENT_SECONDARY,
            DownloadStatus.COMPLETE: ThemeColors.ACCENT_SUCCESS,
            DownloadStatus.ERROR: ThemeColors.ACCENT_ERROR,
            DownloadStatus.PAUSED: ThemeColors.ACCENT_WARNING,
        }
        self.progress_bar.set_color(bar_colors.get(status, ThemeColors.ACCENT_PRIMARY))
    
    def update_item(self, item: DownloadItem):
        old_status = self.item.status
        self.item = item
        
        title_text = item.title[:60] + ("..." if len(item.title) > 60 else "")
        self.title_label.configure(text=title_text)
        
        if item.media_info and not self.channel_label.cget("text"):
            self.channel_label.configure(text=item.media_info.channel)
            self._load_thumbnail()
        
        if old_status != item.status:
            self._update_buttons()
        
        self.update_status()


class EmptyState(ctk.CTkFrame):
    """Empty state placeholder"""
    
    def __init__(self, master, title: str, subtitle: str, icon: str = "📥", **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color="transparent")
        
        icon_label = ctk.CTkLabel(
            self, text=icon,
            font=ctk.CTkFont(size=64),
        )
        icon_label.pack(pady=(40, 16))
        
        title_label = ctk.CTkLabel(
            self, text=title,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=ThemeColors.TEXT_PRIMARY,
        )
        title_label.pack(pady=(0, 8))
        
        subtitle_label = ctk.CTkLabel(
            self, text=subtitle,
            font=ctk.CTkFont(size=14),
            text_color=ThemeColors.TEXT_SECONDARY,
        )
        subtitle_label.pack()
