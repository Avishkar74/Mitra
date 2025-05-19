@echo off
echo Starting Mitra API server...

:: Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo Warning: Virtual environment not found. Please create one with 'python -m venv venv'
)

:: Check if .env file exists
if not exist ".env" (
    echo Warning: .env file not found. Please create one based on .env.example
    echo You can copy .env.example to .env and update with your API keys
)

:: Start the server
echo Starting FastAPI server...
uvicorn main:app --reload --port 8000

:: Keep terminal open if there are errors
pause
