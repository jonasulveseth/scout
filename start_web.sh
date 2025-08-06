#!/bin/bash

# ScoutAI Web Interface Startup Script

echo "🌐 Starting ScoutAI Web Interface..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium

# Start the web interface
echo "🚀 Starting ScoutAI Web Interface..."
echo "📖 Web Interface: http://localhost:5000"
echo "🔌 API Documentation: http://localhost:8003/docs"
echo ""

python web_interface.py 