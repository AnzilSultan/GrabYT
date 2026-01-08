"""
GrabYT - Download Engine
Core download functionality wrapping yt-dlp
"""

import threading
import re
import time
import logging
from pathlib import Path
from typing import Optional, List, Dict, Callable, Any

import yt_dlp

from .models import DownloadItem, DownloadStatus, DownloadType, MediaInfo, FormatInfo
from .config import AppConfig
from .utils import format_speed, format_size, format_eta, sanitize_filename

logger = logging.getLogger(__name__)


class DownloadEngine:
    """Core download engine wrapping yt-dlp"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self._cancel_flags: Dict[str, bool] = {}
        self._pause_flags: Dict[str, bool] = {}
        self._active_downloads: Dict[str, Any] = {}
    
    def fetch_media_info(self, url: str, callback: Callable[[Optional[MediaInfo], str], None]):
        """Fetch media information asynchronously"""
        def _fetch():
            try:
                # First, check if it's a playlist with flat extraction
                ydl_opts_flat = {
                    'quiet': True,
                    'no_warnings': True,
                    'extract_flat': 'in_playlist',
                    'skip_download': True,
                    'socket_timeout': 30,
                }
                
                with yt_dlp.YoutubeDL(ydl_opts_flat) as ydl:
                    info = ydl.extract_info(url, download=False)
                    
                    if info is None:
                        callback(None, "Could not extract video information")
                        return
                    
                    is_playlist = info.get('_type') == 'playlist' or 'entries' in info
                    
                    if is_playlist:
                        # For playlists, use flat extraction to count entries
                        entries = info.get('entries', [])
                        # Convert generator to list but limit to avoid hanging
                        entry_list = []
                        for i, entry in enumerate(entries):
                            if entry:
                                entry_list.append(entry)
                            if i >= 500:  # Limit to 500 entries for counting
                                break
                        
                        playlist_count = len(entry_list)
                        first_entry = entry_list[0] if entry_list else None
                        
                        media_info = MediaInfo(
                            url=url,
                            title=info.get('title', 'Unknown Playlist'),
                            duration=first_entry.get('duration', 0) if first_entry else 0,
                            thumbnail_url=info.get('thumbnail') or (first_entry.get('thumbnail', '') if first_entry else ''),
                            channel=info.get('uploader', info.get('channel', 'Unknown')),
                            upload_date=info.get('upload_date', ''),
                            description=(info.get('description', '') or '')[:500],
                            view_count=info.get('view_count', 0) or 0,
                            formats=[],  # Formats not available in flat extraction
                            is_playlist=True,
                            playlist_count=playlist_count,
                            playlist_title=info.get('title', 'Playlist'),
                            chapters=[],
                            subtitles={},
                            auto_captions={},
                        )
                        callback(media_info, "")
                        return
                
                # For single videos, do full extraction to get formats
                ydl_opts_full = {
                    'quiet': True,
                    'no_warnings': True,
                    'extract_flat': False,
                    'skip_download': True,
                    'socket_timeout': 30,
                }
                
                with yt_dlp.YoutubeDL(ydl_opts_full) as ydl:
                    info = ydl.extract_info(url, download=False)
                    
                    if info is None:
                        callback(None, "Could not extract video information")
                        return
                    
                    media_info = MediaInfo(
                        url=url,
                        title=info.get('title', 'Unknown'),
                        duration=info.get('duration', 0) or 0,
                        thumbnail_url=info.get('thumbnail', ''),
                        channel=info.get('uploader', info.get('channel', 'Unknown')),
                        upload_date=info.get('upload_date', ''),
                        description=(info.get('description', '') or '')[:500],
                        view_count=info.get('view_count', 0) or 0,
                        formats=self._parse_formats(info.get('formats', [])),
                        chapters=info.get('chapters', []),
                        subtitles=info.get('subtitles', {}),
                        auto_captions=info.get('automatic_captions', {}),
                    )
                    
                    callback(media_info, "")
                    
            except yt_dlp.utils.DownloadError as e:
                error_msg = str(e)
                if "Private video" in error_msg:
                    callback(None, "This video is private")
                elif "Video unavailable" in error_msg:
                    callback(None, "Video is unavailable")
                elif "Sign in" in error_msg:
                    callback(None, "This video requires sign-in")
                else:
                    callback(None, f"Error: {error_msg[:100]}")
            except Exception as e:
                logger.exception("Error fetching media info")
                callback(None, f"Error: {str(e)[:100]}")
        
        thread = threading.Thread(target=_fetch, daemon=True)
        thread.start()
        return thread
    
    def _parse_formats(self, formats: List[Dict]) -> List[FormatInfo]:
        """Parse yt-dlp formats into FormatInfo objects"""
        parsed = []
        seen_qualities = set()
        
        for fmt in formats:
            if fmt.get('vcodec') == 'none' and fmt.get('acodec') == 'none':
                continue
                
            height = fmt.get('height', 0) or 0
            fps = fmt.get('fps', 0) or 0
            ext = fmt.get('ext', 'mp4')
            vcodec = fmt.get('vcodec', 'none')
            acodec = fmt.get('acodec', 'none')
            
            if vcodec != 'none' and height:
                quality_label = f"{height}p"
                if fps and fps > 30:
                    quality_label += f"{int(fps)}"
            elif acodec != 'none':
                abr = fmt.get('abr', 0) or 0
                quality_label = f"Audio {int(abr)}kbps" if abr else "Audio"
            else:
                continue
            
            key = f"{quality_label}_{ext}"
            if key in seen_qualities:
                continue
            seen_qualities.add(key)
            
            parsed.append(FormatInfo(
                format_id=fmt.get('format_id', ''),
                ext=ext,
                resolution=f"{fmt.get('width', 0)}x{height}" if height else "",
                fps=fps if fps else None,
                vcodec=vcodec,
                acodec=acodec,
                filesize=fmt.get('filesize') or fmt.get('filesize_approx'),
                tbr=fmt.get('tbr'),
                quality_label=quality_label,
            ))
        
        def sort_key(f):
            match = re.search(r'(\d+)p', f.quality_label)
            if match:
                return (1, int(match.group(1)), f.fps or 0)
            return (0, 0, 0)
        
        return sorted(parsed, key=sort_key, reverse=True)
    
    def download(
        self,
        item: DownloadItem,
        progress_callback: Callable[[DownloadItem], None],
        completion_callback: Callable[[DownloadItem], None]
    ):
        """Start download with progress tracking"""
        
        def _download():
            from datetime import datetime
            self._cancel_flags[item.id] = False
            self._pause_flags[item.id] = False
            
            try:
                item.status = DownloadStatus.DOWNLOADING
                item.started_at = datetime.now()
                progress_callback(item)
                
                output_dir = Path(self.config.download_path)
                
                if self.config.organize_by_channel and item.media_info and item.media_info.channel:
                    safe_channel = sanitize_filename(item.media_info.channel)
                    output_dir = output_dir / safe_channel
                
                if self.config.organize_by_playlist and item.media_info and item.media_info.is_playlist:
                    safe_playlist = sanitize_filename(item.media_info.playlist_title)
                    output_dir = output_dir / safe_playlist
                
                output_dir.mkdir(parents=True, exist_ok=True)
                
                ydl_opts = {
                    'outtmpl': str(output_dir / self.config.filename_template),
                    'progress_hooks': [lambda d: self._progress_hook(d, item, progress_callback)],
                    'postprocessor_hooks': [lambda d: self._postprocessor_hook(d, item, progress_callback)],
                    'quiet': True,
                    'no_warnings': True,
                    'noprogress': True,
                }
                
                if item.download_type == DownloadType.AUDIO:
                    ydl_opts['format'] = 'bestaudio/best'
                    ydl_opts['postprocessors'] = [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': self.config.default_audio_format,
                        'preferredquality': self.config.default_audio_bitrate,
                    }]
                else:
                    if item.format_id and item.format_id != "best":
                        ydl_opts['format'] = f"{item.format_id}+bestaudio/best"
                    else:
                        quality_map = {
                            "4K": "bestvideo[height<=2160]+bestaudio/best",
                            "1440p": "bestvideo[height<=1440]+bestaudio/best",
                            "1080p": "bestvideo[height<=1080]+bestaudio/best",
                            "720p": "bestvideo[height<=720]+bestaudio/best",
                            "480p": "bestvideo[height<=480]+bestaudio/best",
                            "360p": "bestvideo[height<=360]+bestaudio/best",
                            "Best": "bestvideo+bestaudio/best",
                        }
                        ydl_opts['format'] = quality_map.get(item.quality, "best")
                
                ydl_opts['merge_output_format'] = 'mp4'
                
                postprocessors = ydl_opts.get('postprocessors', [])
                
                if self.config.embed_thumbnail or item.embed_thumbnail:
                    postprocessors.append({'key': 'EmbedThumbnail'})
                    ydl_opts['writethumbnail'] = True
                
                if self.config.embed_metadata or item.embed_metadata:
                    postprocessors.append({'key': 'FFmpegMetadata'})
                
                ydl_opts['postprocessors'] = postprocessors
                
                if self.config.download_subtitles or item.download_subtitles:
                    ydl_opts['writesubtitles'] = True
                    ydl_opts['subtitleslangs'] = item.subtitle_langs or self.config.subtitle_languages
                    if self.config.auto_generated_subs:
                        ydl_opts['writeautomaticsub'] = True
                
                if self.config.ffmpeg_path:
                    ydl_opts['ffmpeg_location'] = self.config.ffmpeg_path
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    self._active_downloads[item.id] = ydl
                    
                    if self._cancel_flags.get(item.id):
                        item.status = DownloadStatus.CANCELLED
                        completion_callback(item)
                        return
                    
                    ydl.download([item.url])
                
                if self._cancel_flags.get(item.id):
                    item.status = DownloadStatus.CANCELLED
                elif self._pause_flags.get(item.id):
                    item.status = DownloadStatus.PAUSED
                else:
                    item.status = DownloadStatus.COMPLETE
                    item.progress = 100.0
                    item.completed_at = datetime.now()
                
                completion_callback(item)
                
            except yt_dlp.utils.DownloadError as e:
                item.status = DownloadStatus.ERROR
                item.error_message = str(e)[:200]
                logger.error(f"Download error for {item.url}: {e}")
                completion_callback(item)
            except Exception as e:
                item.status = DownloadStatus.ERROR
                item.error_message = str(e)[:200]
                logger.exception(f"Unexpected error downloading {item.url}")
                completion_callback(item)
            finally:
                self._cancel_flags.pop(item.id, None)
                self._pause_flags.pop(item.id, None)
                self._active_downloads.pop(item.id, None)
        
        thread = threading.Thread(target=_download, daemon=True)
        thread.start()
        return thread
    
    def _progress_hook(self, d: Dict, item: DownloadItem, callback: Callable):
        """Handle download progress updates"""
        if self._cancel_flags.get(item.id):
            raise yt_dlp.utils.DownloadError("Download cancelled by user")
        
        while self._pause_flags.get(item.id):
            time.sleep(0.5)
            if self._cancel_flags.get(item.id):
                raise yt_dlp.utils.DownloadError("Download cancelled by user")
        
        status = d.get('status')
        
        if status == 'downloading':
            item.status = DownloadStatus.DOWNLOADING
            
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            downloaded = d.get('downloaded_bytes', 0)
            
            if total > 0:
                item.progress = (downloaded / total) * 100
            
            item.speed = format_speed(d.get('speed', 0))
            item.eta = format_eta(d.get('eta', 0))
            item.filesize = format_size(total)
            item.downloaded = format_size(downloaded)
            
            if d.get('filename'):
                item.output_path = d['filename']
            
            callback(item)
            
        elif status == 'finished':
            item.status = DownloadStatus.PROCESSING
            item.progress = 100.0
            if d.get('filename'):
                item.output_path = d['filename']
            callback(item)
    
    def _postprocessor_hook(self, d: Dict, item: DownloadItem, callback: Callable):
        """Handle post-processing progress"""
        status = d.get('status')
        
        if status == 'started':
            item.status = DownloadStatus.MERGING
            callback(item)
        elif status == 'finished':
            item.status = DownloadStatus.PROCESSING
            callback(item)
    
    def cancel(self, item_id: str):
        """Cancel a download"""
        self._cancel_flags[item_id] = True
        logger.info(f"Cancelling download: {item_id}")
    
    def pause(self, item_id: str):
        """Pause a download"""
        self._pause_flags[item_id] = True
        logger.info(f"Pausing download: {item_id}")
    
    def resume(self, item_id: str):
        """Resume a download"""
        self._pause_flags[item_id] = False
        logger.info(f"Resuming download: {item_id}")
