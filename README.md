# ScoutAI - AI-driven Information Scouting Service

ScoutAI är en modulär och AI-baserad tjänst som automatiskt söker, samlar in, utvärderar och lagrar information från webben baserat på en angiven sökterm.

## 🚀 Features

- **Web Interface**: Modern, responsive web UI with real-time logging
- **Real-time Monitoring**: Live log streaming via WebSocket
- **Web Search**: DuckDuckGo integration for finding relevant URLs
- **Web Scraping**: Headless browser scraping with Playwright
- **AI Integration**: Seamless integration with Brain API for RAG functionality
- **Content Processing**: Automatic content chunking and embedding
- **Session Management**: Complete session lifecycle management
- **REST API**: Full REST API for integration with other services

## 📋 Requirements

- Python 3.8+
- Brain API service running on `http://127.0.0.1:8000`
- Internet connection for web scraping

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd scout
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**
   ```bash
   playwright install chromium
   ```

4. **Configure environment** (optional)
   Create a `.env` file with your configuration:
   ```env
   MAX_URLS=10
   TIME_LIMIT_SECONDS=300
   SCOUT_DB_PATH=scout.db
   BRAIN_API_URL=http://127.0.0.1:8000
   SUMMARY_QUESTION="Vad har vi lärt oss?"
   API_HOST=0.0.0.0
   API_PORT=8003
   ```

## 🚀 Running the Service

### Option 1: Install as System Service (Recommended for Production)
Install ScoutAI as a systemd service that runs automatically on startup:
```bash
sudo ./install_service.sh
```

Then manage with:
```bash
./service_manager.sh status
./service_manager.sh logs
```

### Option 2: Web Interface (Development)
Start the web interface with real-time logging:
```bash
./start_web.sh
```

The web interface will be available at `http://localhost:5000`

### Option 3: API Server Only
Start just the REST API server:
```bash
python main.py
```

The API will start on `http://0.0.0.0:8003`

### Option 4: Using uvicorn directly
```bash
uvicorn main:app --host 0.0.0.0 --port 8003 --reload
```

## 🌐 Web Interface

The ScoutAI web interface provides a user-friendly way to interact with the service:

### Features
- **Real-time Logging**: Watch the scouting process live as it happens
- **Session Management**: View and manage all scout sessions
- **AI Summaries**: Get AI-generated summaries of scouted content
- **Responsive Design**: Works on desktop and mobile devices

### Access
- **Web Interface**: http://localhost:5000
- **API Documentation**: http://localhost:8003/docs

### Usage
1. Enter your search term (e.g., "företaget XYZ")
2. Configure max URLs and time limit
3. Click "Start Scout Session"
4. Watch real-time logs as the system searches and scrapes
5. View AI-generated summaries when available

## 📚 API Documentation

Once the service is running, you can access the interactive API documentation at:
- Swagger UI: `http://localhost:8003/docs`
- ReDoc: `http://localhost:8003/redoc`

## 🔌 API Endpoints

### Core Scout Endpoints

#### `POST /scout`
Create and start a new scout session.

**Request:**
```json
{
  "search_term": "företaget XYZ",
  "max_urls": 10,
  "time_limit_seconds": 300
}
```

**Response:**
```json
{
  "scout_id": "scout-abc12345",
  "status": "pending",
  "message": "Scout session created and started. Searching for: företaget XYZ"
}
```

#### `GET /scout/{scout_id}`
Get scout session details.

#### `GET /scout/{scout_id}/urls`
Get all URLs visited in a scout session.

#### `GET /scout/{scout_id}/summary`
Get a summary for a scout session (requires Brain API).

#### `DELETE /scout/{scout_id}`
Delete a scout session and its Brain collection.

#### `POST /scout/{scout_id}/stop`
Stop an active scout session.

#### `GET /scouts`
List all scout sessions.

### Health and Monitoring

#### `GET /health`
Health check endpoint.

#### `GET /brain/health`
Check Brain API health.

#### `GET /brain/collections`
List all collections in Brain.

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MAX_URLS` | Max number of URLs to scrape | 10 |
| `TIME_LIMIT_SECONDS` | Time limit per session | 300 |
| `SCOUT_DB_PATH` | Local database file | scout.db |
| `BRAIN_API_URL` | Brain API URL | http://127.0.0.1:8000 |
| `SUMMARY_QUESTION` | Default question for summaries | "Vad har vi lärt oss?" |
| `API_HOST` | API host | 0.0.0.0 |
| `API_PORT` | API port | 8003 |

## 🧠 Brain Integration

ScoutAI integrates with Brain, a local AI Ingestor & RAG Service. Each scout session creates a dedicated collection in Brain with the format `scout_{scout_id}`.

### Brain API Endpoints Used

- `POST /ingest` - Ingest content chunks
- `POST /query` - Query for summaries
- `POST /collections` - Create collections
- `DELETE /collections/{id}` - Delete collections

## 📊 Session Lifecycle

1. **PENDING**: Session created, waiting to start
2. **RUNNING**: Actively searching and scraping
3. **COMPLETED**: Successfully finished
4. **FAILED**: Error occurred during execution
5. **STOPPED**: Manually stopped or timed out

## 🔍 Example Usage

### Start a Scout Session
```bash
curl -X POST "http://localhost:8003/scout" \
  -H "Content-Type: application/json" \
  -d '{
    "search_term": "företaget XYZ",
    "max_urls": 5,
    "time_limit_seconds": 180
  }'
```

### Check Session Status
```bash
curl "http://localhost:8003/scout/scout-abc12345"
```

### Get Summary
```bash
curl "http://localhost:8003/scout/scout-abc12345/summary"
```

## 🛡️ Security

- API is accessible on `127.0.0.1:8003` for local network access
- Brain API is only accessible on `127.0.0.1:8000`
- No authentication implemented in v0.1 (planned for v0.2+)

## 🐛 Troubleshooting

### Common Issues

1. **Brain API not accessible**
   - Ensure Brain service is running on `http://127.0.0.1:8000`
   - Check Brain API health: `GET /brain/health`

2. **Playwright browser issues**
   - Install browsers: `playwright install chromium`
   - Check browser installation: `playwright --version`

3. **Database issues**
   - Check file permissions for `scout.db`
   - Ensure SQLite is available

4. **Scraping failures**
   - Check internet connection
   - Some sites may block automated access
   - Check logs for specific error messages

## 📝 Development

### Project Structure
```
scout/
├── main.py                    # FastAPI application
├── web_interface.py           # Flask web interface
├── models.py                  # Pydantic models
├── config.py                  # Configuration management
├── database.py                # SQLite database layer
├── brain_client.py            # Brain API integration
├── scraper.py                 # Web scraping functionality
├── scout_service.py           # Main service logic
├── logging_config.py          # Logging configuration
├── requirements.txt           # Python dependencies
├── templates/index.html       # Web interface template
├── scoutai.service           # Systemd service file
├── scoutai-api.service       # API service file
├── install_service.sh        # Service installation script
├── service_manager.sh        # Service management script
└── README.md                 # This file
```

### Service Management
For production deployments, use the service management tools:
- `install_service.sh` - Install as systemd service
- `service_manager.sh` - Manage services easily
- `SERVICE_INSTALLATION.md` - Detailed service guide

### Adding New Features

1. **New API endpoints**: Add to `main.py`
2. **New models**: Add to `models.py`
3. **Database changes**: Update `database.py`
4. **Scraping improvements**: Modify `scraper.py`

## 📄 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check the troubleshooting section above
- Review the API documentation at `/docs` 