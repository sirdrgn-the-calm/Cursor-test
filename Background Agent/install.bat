@echo off
echo ========================================
echo Background Agent - Installation
echo ========================================
echo.
echo Installing Python dependencies...
pip install -r requirements.txt
echo.
echo Installing Playwright browsers...
playwright install chromium
echo.
echo Creating .env file...
if not exist .env (
    copy .env.example .env
    echo .env file created. Please edit it with your API keys.
) else (
    echo .env file already exists.
)
echo.
echo Installation complete!
echo.
echo Next steps:
echo 1. Edit .env file with your API keys (optional)
echo 2. Run start.bat to start the application
echo 3. Open http://localhost:8000 in your browser
echo.
pause

