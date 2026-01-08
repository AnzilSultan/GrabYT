# GrabYT - Professional YouTube & Media Downloader

<p align="center">
  <img src="Icon.png" alt="GrabYT Logo" width="128" height="128">
</p>

<p align="center">
  A premium desktop application for downloading videos and audio from YouTube and 1000+ other platforms, powered by yt-dlp.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Windows-lightgrey.svg" alt="Platform">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/github/v/release/yourusername/GrabYT?include_prereleases" alt="Release">
</p>

## Download

**[Download Latest Release]([https://github.com/yourusername/GrabYT/releases/latest])** - Portable `.exe` (no installation required)

## Features

### Core Capabilities
- **Universal Platform Support** - YouTube, Vimeo, Twitter/X, TikTok, Instagram, and 1000+ more sites
- **Single & Batch Downloads** - Download individual videos or multiple URLs at once
- **Playlist Support** - Full playlist and channel downloads with smart indexing
- **Quality Selection** - Choose from available resolutions (4K, 1080p, 720p, etc.)
- **Audio Extraction** - Download audio-only in MP3, M4A, OPUS, WAV, or FLAC
- **Automatic Merging** - Seamless audio/video merging via FFmpeg

### Download Management
- **Queue System** - Manage multiple downloads with priority ordering
- **Pause/Resume** - Pause and resume downloads at any time
- **Concurrent Downloads** - Configure 1-5 simultaneous downloads
- **Progress Tracking** - Real-time progress, speed, ETA, and file size display
- **Duplicate Detection** - Prevents re-downloading the same content

### Media Features
- **Thumbnail Preview** - See video thumbnails before downloading
- **Metadata Embedding** - Embed title, artist, date, and description
- **Thumbnail Embedding** - Embed thumbnails into video/audio files
- **Subtitle Download** - Download subtitles with language selection
- **Chapter Preservation** - Keep video chapters intact

### User Experience
- **Draggable Window** - Custom borderless window you can drag from the header
- **Quick Download Location** - Change download folder right from the home screen
- **Play & Open Actions** - Play downloaded files or open folder with one click
- **Modern Dark UI** - Premium dark theme with 7 accent color options
- **App-Wide Theming** - Accent colors apply across all UI components
- **Instant URL Validation** - Visual feedback for URL validity
- **Video Preview** - Preview video info, duration, and quality options
- **Toast Notifications** - Non-intrusive status notifications
- **Portable** - Single executable, no installation needed

## Screenshots

The application features a clean, modern interface with:
- Left sidebar for URL input and video preview
- Main area showing download queue with progress cards
- Settings panel with organized preference sections

## Installation

### Prerequisites
- Python 3.9 or higher
- FFmpeg (for video/audio merging)

### Quick Start

1. **Clone or download the repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg** (if not already installed)
   - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
   - Or use: `winget install ffmpeg`

4. **Run the application**
   ```bash
   python main.py
   ```

## Building Portable Executable

### Using PyInstaller

1. **Install PyInstaller**
   ```bash
   pip install pyinstaller
   ```

2. **Build the executable**
   ```bash
   pyinstaller grabyt.spec
   ```

3. **Find the executable**
   The portable `.exe` will be in `dist/GrabYT.exe`

### Manual Build (Alternative)
```bash
pyinstaller --onefile --windowed --name GrabYT main.py
```

### Build Notes
- The executable is self-contained and portable
- FFmpeg must still be available on the system or bundled separately
- First launch may take a few seconds while extracting resources

## Usage Guide

### Basic Download
1. Paste a video URL into the input field
2. Click "Fetch Info" to load video details
3. Select Video or Audio download type
4. Choose quality/bitrate
5. Click "Download"

### Batch Downloads
- Paste multiple URLs (one per line) or playlist URLs
- Each video is queued automatically
- Monitor progress in the download queue

### Settings
Access settings via the gear icon to configure:
- **Download Location** - Where files are saved
- **Quality Preferences** - Default video/audio quality
- **Concurrent Downloads** - Number of simultaneous downloads
- **File Organization** - Organize by channel or playlist
- **Embedding Options** - Thumbnail and metadata embedding
- **Subtitle Settings** - Language preferences
- **Appearance** - Accent color selection

## Architecture

```
GrabYT/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── grabyt.spec            # PyInstaller build configuration
├── README.md              # Documentation
└── src/
    ├── __init__.py
    ├── constants.py       # Theme colors, paths, app info
    ├── models.py          # Data models (DownloadItem, MediaInfo)
    ├── config.py          # Settings persistence
    ├── utils.py           # Utility functions
    ├── engine.py          # yt-dlp wrapper, download logic
    ├── queue_manager.py   # Download queue management
    ├── thumbnail_manager.py # Async thumbnail loading/caching
    ├── ui_components.py   # Reusable UI widgets
    ├── settings_panel.py  # Settings interface
    └── main_window.py     # Main application window
```

### Design Decisions

**UI Framework**: CustomTkinter was chosen for:
- Modern widget appearance out-of-the-box
- Native dark/light theme support
- Cross-platform compatibility
- No external web dependencies (unlike Electron)

**Threading Model**:
- Download operations run in background threads
- UI updates scheduled via `after()` for thread safety
- ThreadPoolExecutor for concurrent thumbnail fetching

**State Management**:
- Centralized queue manager handles all download state
- Callback pattern for UI updates
- Config persisted as JSON

## Performance Notes

- **Memory Efficient** - Thumbnails cached to disk, lazy-loaded
- **Non-Blocking UI** - All network/disk operations are async
- **Smart Caching** - Thumbnail and metadata caching reduces API calls
- **Graceful Degradation** - Handles network failures without crashing

## Troubleshooting

### FFmpeg Not Found
- Ensure FFmpeg is installed and in system PATH
- Or set custom FFmpeg path in Settings

### Download Fails
- Check if the URL is valid and accessible
- Some videos may be region-locked or private
- Try updating yt-dlp: `pip install -U yt-dlp`

### UI Appears Blurry (Windows)
- Right-click the exe → Properties → Compatibility
- Check "Override high DPI scaling behavior"

## Dependencies

| Package | Purpose |
|---------|---------|
| customtkinter | Modern UI framework |
| Pillow | Image processing |
| yt-dlp | Download engine |
| requests | HTTP client |
| darkdetect | System theme detection |

## License

MIT License - See LICENSE file for details.

## Credits

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Core download functionality
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern UI widgets
- [FFmpeg](https://ffmpeg.org/) - Media processing

---

**GrabYT** - Download smarter, not harder.
