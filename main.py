"""
GrabYT - Professional YouTube & Media Downloader
Main entry point for the application

Usage:
    python main.py

Requirements:
    - Python 3.9+
    - See requirements.txt for dependencies
"""

import sys
import logging
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.constants import LOG_FILE, APP_NAME, APP_VERSION

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main application entry point"""
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    
    try:
        from src.main_window import MainWindow
        
        app = MainWindow()
        app.mainloop()
        
    except ImportError as e:
        logger.error(f"Import error: {e}")
        print(f"\nError: Missing dependency - {e}")
        print("Please install requirements: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.exception("Unhandled exception")
        print(f"\nFatal error: {e}")
        sys.exit(1)
    
    logger.info("Application closed")


if __name__ == "__main__":
    main()
