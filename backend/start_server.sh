#!/bin/bash
echo "Starting Mitra API server..."

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
else
    echo "Warning: Virtual environment not found. Please create one with 'python -m venv venv'"
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found. Please create one based on .env.example"
    echo "You can copy .env.example to .env and update with your API keys"
fi

# Start the server
echo "Starting FastAPI server..."
uvicorn main:app --reload --port 8000
