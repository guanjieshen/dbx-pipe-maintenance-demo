#!/bin/bash
# Quick start script for Pipeline Maintenance Demo

echo "================================================"
echo "Pipeline Maintenance Demo - Quick Start"
echo "================================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if .env exists, if not create from example
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cat > .env << 'EOF'
# Demo Mode - Set to False when real endpoints are configured
DEMO_MODE=True

# Transcription API Configuration
TRANSCRIPTION_ENDPOINT=
TRANSCRIPTION_API_KEY=

# Databricks Configuration
DATABRICKS_HOST=
DATABRICKS_TOKEN=
LLM_ENDPOINT=
LLM_MODEL_NAME=databricks-dbrx-instruct

# App Configuration
APP_PORT=8050
APP_HOST=0.0.0.0
DEBUG=True
EOF
    echo ".env file created!"
fi

echo ""
echo "================================================"
echo "Starting application in DEMO MODE..."
echo "================================================"
echo ""
echo "Access the application at: http://localhost:8050"
echo ""
echo "To stop the server, press Ctrl+C"
echo ""

# Start the application
python app.py

