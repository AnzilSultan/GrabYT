@echo off
REM GrabYT Build Script for Windows
REM Creates a portable executable using PyInstaller

echo ========================================
echo GrabYT Build Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if PyInstaller is installed
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Building portable executable...
echo.

REM Build using spec file
pyinstaller grabyt.spec --clean

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build complete!
echo ========================================
echo.
echo Executable location: dist\GrabYT.exe
echo.
echo Note: FFmpeg must be installed separately
echo       or bundled with the executable.
echo.
pause
