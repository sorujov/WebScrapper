@echo off
REM ================================================
REM IKTA Media Monitoring System - Project Structure
REM ================================================

echo Creating IKTA Media Monitor project structure...
echo.

REM Main project root
mkdir ikta_media_monitor
cd ikta_media_monitor

REM Core application structure
mkdir src
mkdir src\scrapers
mkdir src\analyzers
mkdir src\storage
mkdir src\notifications
mkdir src\utils
mkdir src\config

REM Data directories
mkdir data
mkdir data\raw
mkdir data\processed
mkdir data\archive

REM Logs and monitoring
mkdir logs
mkdir logs\scrapers
mkdir logs\errors
mkdir logs\sentiment

REM Reports and outputs
mkdir reports
mkdir reports\daily
mkdir reports\visualizations

REM Testing
mkdir tests
mkdir tests\unit
mkdir tests\integration

REM Documentation
mkdir docs

REM Configuration files directory
mkdir config

REM Templates directory
mkdir templates

echo.
echo ========================================
echo Project structure created successfully!
echo ========================================
echo.
echo Directory: %CD%
echo.
echo Next steps:
echo 1. Copy all PHASE-0 files to this folder
echo 2. Create virtual environment: python -m venv venv
echo 3. Activate: venv\Scripts\activate
echo 4. Install dependencies: pip install -r requirements.txt
echo 5. Configure .env file
echo.

pause
