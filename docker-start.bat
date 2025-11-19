@echo off
REM SkillMatch AI - Docker Quick Start Script for Windows

echo ==========================================
echo SkillMatch AI - Docker Quick Start
echo ==========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo X Docker is not installed. Please install Docker Desktop first:
    echo    https://www.docker.com/products/docker-desktop
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo X Docker Compose is not installed. Please install Docker Compose:
    echo    https://docs.docker.com/compose/install/
    exit /b 1
)

echo [OK] Docker and Docker Compose are installed
echo.

REM Check if .env file exists
if not exist .env (
    echo [INFO] Creating .env file from template...
    copy .env.docker.example .env
    echo [WARNING] Please edit .env file and update passwords and secret keys!
    echo           Then run this script again.
    pause
    exit /b 0
)

echo [OK] Environment file found
echo.

REM Ask user which mode to run
echo Select mode:
echo 1) Production (optimized, no hot-reload)
echo 2) Development (with hot-reload)
set /p choice="Enter choice [1-2]: "

if "%choice%"=="1" (
    echo.
    echo [START] Starting SkillMatch AI in production mode...
    docker-compose up -d
) else if "%choice%"=="2" (
    echo.
    echo [START] Starting SkillMatch AI in development mode...
    docker-compose -f docker-compose.dev.yml up
) else (
    echo Invalid choice. Exiting.
    exit /b 1
)

echo.
echo ==========================================
echo [OK] SkillMatch AI is starting!
echo ==========================================
echo.
echo Access the application at:
echo   Frontend: http://localhost:3000
echo   Backend:  http://localhost:5000
echo   Health:   http://localhost:5000/health
echo.
echo View logs with:
echo   docker-compose logs -f
echo.
echo Stop with:
echo   docker-compose down
echo.
pause
