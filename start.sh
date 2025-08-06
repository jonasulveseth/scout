#!/bin/bash

# ScoutAI Startup Script

echo "🚀 Starting ScoutAI Service..."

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

# Start the service
echo "🚀 Starting ScoutAI API server..."
echo "📖 API Documentation: http://localhost:8003/docs"
echo "🔍 Health Check: http://localhost:8003/health"
echo ""

python main.py 