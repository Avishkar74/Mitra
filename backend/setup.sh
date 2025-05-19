#!/bin/bash
echo "Setting up Mitra Backend..."

# Create virtual environment
python3 -m venv venv
echo "Virtual environment created"

# Activate virtual environment
source venv/bin/activate
echo "Virtual environment activated"

# Install dependencies
pip install -r requirements.txt
echo "Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please update the .env file with your API keys"
fi

echo "Setup complete! Run ./start_server.sh to start the server."
