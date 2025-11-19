@echo off
echo ========================================
echo SkillMatch AI - Setup Script
echo ========================================
echo.

echo Setting up Backend...
cd backend
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cd ..

echo.
echo Setting up Frontend...
cd frontend
call npm install
cd ..

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the backend:
echo   cd backend
echo   venv\Scripts\activate
echo   python app.py
echo.
echo To start the frontend:
echo   cd frontend
echo   npm run dev
echo.
