@echo off
echo Installing Image Scraper Dependencies...
echo ========================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from python.org
    pause
    exit /b 1
)

echo Python found. Installing required packages...

REM Install required packages
pip install -r requirements.txt

if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Installation complete!
echo.
echo To run the image scraper:
echo 1. Basic version (sample images): python image_scraper.py
echo 2. Advanced version (real images): python advanced_image_scraper.py
echo.
pause
