@echo off
echo Setting up Mitra Backend...

:: Create virtual environment
python -m venv venv
echo Virtual environment created

:: Activate virtual environment
call venv\Scripts\activate.bat
echo Virtual environment activated

:: Install dependencies
pip install -r requirements.txt
echo Dependencies installed

:: Create .env file if it doesn't exist
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please update the .env file with your API keys
)

echo Setup complete! Run start_server.bat to start the server.
