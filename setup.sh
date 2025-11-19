#!/bin/bash

echo "========================================"
echo "SkillMatch AI - Setup Script"
echo "========================================"
echo

echo "Setting up Backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cd ..

echo
echo "Setting up Frontend..."
cd frontend
npm install
cd ..

echo
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo
echo "To start the backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python app.py"
echo
echo "To start the frontend:"
echo "  cd frontend"
echo "  npm run dev"
echo
