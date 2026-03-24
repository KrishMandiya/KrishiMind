@echo off
set "GROQ_API_KEY=YOUR_GROQ_API_KEY_HERE"

cd backend

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

echo Starting backend on port 8000...
start "KrishiMind Backend" cmd /k "set GROQ_API_KEY=%GROQ_API_KEY% && call venv\Scripts\activate.bat && uvicorn main:app --port 8000"

echo Waiting 3 seconds for backend...
timeout /t 3 /nobreak > nul

cd ..\frontend
echo Starting frontend on port 3000...
start "KrishiMind Frontend" cmd /k "python -m http.server 3000"

echo Waiting 2 seconds for frontend...
timeout /t 2 /nobreak > nul

echo Opening browser...
start http://localhost:3000

echo KrishiMind is now running!
