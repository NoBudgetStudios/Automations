@echo off
echo ===============================
echo Pulling latest changes...
echo ===============================

git pull

if errorlevel 1 (
    echo.
    echo Pull failed.
    pause
    exit /b 1
)

echo.
echo ===============================
echo Pull completed successfully!
echo ===============================
pause