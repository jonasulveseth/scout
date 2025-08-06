# ScoutAI Quick Start Guide

Get ScoutAI up and running in minutes!

## 🚀 Quick Installation

### Option 1: Web Interface (Recommended)
```bash
# Make sure you're in the scout directory
cd scout

# Start the web interface
./start_web.sh
```

Then visit http://localhost:5000 for the web interface.

### Option 2: API Only
```bash
# Make sure you're in the scout directory
cd scout

# Run the startup script
./start.sh
```

### Option 3: Manual installation
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Start the service
python main.py
```

## 🌐 Web Interface Features

The web interface provides:
- **Real-time Logging**: Watch the scouting process live
- **Session Management**: View all scout sessions
- **AI Summaries**: Get AI-generated summaries
- **Responsive Design**: Works on all devices

## 🧪 Quick Test

Once the service is running, test it with:

```bash
# In another terminal
python test_scout.py
```

## 📖 API Documentation

Visit the interactive API documentation:
- **Swagger UI**: http://localhost:8003/docs
- **ReDoc**: http://localhost:8003/redoc

## 🔍 Quick API Test

### Start a scout session:
```bash
curl -X POST "http://localhost:8003/scout" \
  -H "Content-Type: application/json" \
  -d '{
    "search_term": "Python programming",
    "max_urls": 3,
    "time_limit_seconds": 60
  }'
```

### Check session status:
```bash
curl "http://localhost:8003/scout/scout-abc12345"
```

### Get visited URLs:
```bash
curl "http://localhost:8003/scout/scout-abc12345/urls"
```

## 🐳 Docker Quick Start

### Build and run with Docker:
```bash
# Build the image
docker build -t scoutai .

# Run the container
docker run -p 8003:8003 scoutai
```

### Or use Docker Compose:
```bash
# Start the service
docker-compose up -d

# Check logs
docker-compose logs -f scoutai
```

## ⚙️ Configuration

Create a `.env` file to customize settings:

```env
MAX_URLS=10
TIME_LIMIT_SECONDS=300
BRAIN_API_URL=http://127.0.0.1:8000
API_HOST=0.0.0.0
API_PORT=8003
```

## 🧠 Brain Integration

For full functionality, ensure Brain API is running on `http://127.0.0.1:8000`.

Check Brain health:
```bash
curl "http://localhost:8003/brain/health"
```

## 🐛 Troubleshooting

### Service won't start:
- Check Python version: `python3 --version` (needs 3.8+)
- Install dependencies: `pip install -r requirements.txt`
- Install browsers: `playwright install chromium`

### Scraping issues:
- Check internet connection
- Some sites may block automated access
- Check service logs for specific errors

### Brain API issues:
- Ensure Brain service is running
- Check Brain API URL in configuration
- Verify Brain API endpoints are accessible

## 📞 Need Help?

- Check the full README.md for detailed documentation
- Review API documentation at http://localhost:8003/docs
- Run the test script: `python test_scout.py` 