# AI-Based Timetable Generator
# Batch script to run the application on Windows

@echo off
echo ================================================
echo   AI-Based Timetable Generator
echo ================================================
echo.

:menu
echo Select an option:
echo 1. Install Dependencies
echo 2. Run Web Application
echo 3. Run Command-Line Demo
echo 4. Run Quick Start Example
echo 5. Exit
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto install
if "%choice%"=="2" goto webapp
if "%choice%"=="3" goto cli
if "%choice%"=="4" goto quickstart
if "%choice%"=="5" goto end

echo Invalid choice. Please try again.
echo.
goto menu

:install
echo.
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Installation complete!
echo.
pause
goto menu

:webapp
echo.
echo Starting web application...
echo Access the application at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py
pause
goto menu

:cli
echo.
echo Running command-line demo...
echo.
python main.py
echo.
pause
goto menu

:quickstart
echo.
echo Running quick start example...
echo.
python examples\quick_start.py
echo.
pause
goto menu

:end
echo.
echo Thank you for using AI-Based Timetable Generator!
echo.
pause
