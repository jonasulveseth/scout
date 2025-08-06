from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
import asyncio
import threading
import time
import uuid
from datetime import datetime
import json
import logging
from typing import Dict, Any

# Import ScoutAI components
from scout_service import scout_service
from models import ScoutRequest
from logging_config import setup_logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'scoutai-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store active sessions for real-time updates
active_sessions: Dict[str, Dict[str, Any]] = {}

class ScoutLogger:
    """Custom logger that emits to WebSocket."""
    
    def __init__(self, scout_id: str, socketio):
        self.scout_id = scout_id
        self.socketio = socketio
    
    def log(self, message: str, level: str = "info"):
        """Log a message and emit to WebSocket."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "message": message,
            "scout_id": self.scout_id
        }
        
        # Emit to WebSocket
        self.socketio.emit('log_message', log_entry, room=self.scout_id)
        print(f"[{timestamp}] {level.upper()}: {message}")
    
    def info(self, message: str):
        """Log info message."""
        self.log(message, "info")
    
    def error(self, message: str):
        """Log error message."""
        self.log(message, "error")
    
    def warning(self, message: str):
        """Log warning message."""
        self.log(message, "warning")
    
    def debug(self, message: str):
        """Log debug message."""
        self.log(message, "debug")


class WebSocketLogHandler(logging.Handler):
    """Custom logging handler that sends messages via WebSocket."""
    
    def __init__(self, scout_id: str, socketio):
        super().__init__()
        self.scout_id = scout_id
        self.socketio = socketio
    
    def emit(self, record):
        """Emit log record to WebSocket."""
        try:
            message = self.format(record)
            level = record.levelname.lower()
            if level == 'warning':
                level = 'warning'
            elif level == 'error':
                level = 'error'
            elif level == 'debug':
                level = 'debug'
            else:
                level = 'info'
            
            self.socketio.emit('log_message', {
                'message': message,
                'level': level
            }, room=self.scout_id)
        except Exception:
            self.handleError(record)

def run_scout_async(scout_id: str, search_term: str, max_urls: int, time_limit: int):
    """Run scout session in background thread."""
    try:
        # Create custom logger
        logger = ScoutLogger(scout_id, socketio)
        
        # Set up logging for the scout session
        import logging
        scout_logger = logging.getLogger(f"scout_{scout_id}")
        scout_logger.setLevel(logging.INFO)
        
        # Add WebSocket handler to the logger
        ws_handler = WebSocketLogHandler(scout_id, socketio)
        ws_handler.setLevel(logging.INFO)
        scout_logger.addHandler(ws_handler)
        
        # Log start
        logger.log(f"Starting scout session for: '{search_term}'", "info")
        
        # Create scout request
        scout_request = ScoutRequest(
            search_term=search_term,
            max_urls=max_urls,
            time_limit_seconds=time_limit
        )
        
        # Create session
        session_obj = scout_service.create_session(scout_request)
        logger.log(f"Created session: {session_obj.scout_id}", "info")
        
        # Update active sessions - use the scout service's session ID
        active_sessions[scout_id] = {
            "session": session_obj,
            "scout_id": session_obj.scout_id,  # Store the actual scout ID
            "status": "running",
            "started_at": datetime.now(),
            "search_term": search_term
        }
        
        # Emit session created
        socketio.emit('session_created', {
            "scout_id": session_obj.scout_id,
            "status": session_obj.status.value
        }, room=scout_id)
        
        # Run the scout process
        async def run_scout():
            try:
                await scout_service.start_scouting(session_obj.scout_id, web_session_id=scout_id)
                
                # Get final session status
                final_session = scout_service.get_session(session_obj.scout_id)
                if final_session:
                    logger.log(f"Scout session completed with status: {final_session.status.value}", "info")
                    
                    if final_session.status.value == "completed":
                        urls = scout_service.get_session_urls(session_obj.scout_id)
                        logger.log(f"Visited {len(urls)} URLs", "success")
                        
                        # Try to get summary if Brain is available
                        try:
                            summary = scout_service.get_summary(session_obj.scout_id)
                            if summary:
                                logger.log("Generated AI summary successfully", "success")
                                socketio.emit('summary_ready', summary, room=scout_id)
                            else:
                                logger.log("No summary available (Brain API may not be running)", "warning")
                        except Exception as e:
                            logger.log(f"Could not generate summary: {str(e)}", "warning")
                    else:
                        logger.log(f"Session failed: {final_session.error_message}", "error")
                
            except Exception as e:
                logger.log(f"Error during scouting: {str(e)}", "error")
        
        # Run in event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(run_scout())
        finally:
            loop.close()
            
    except Exception as e:
        logger = ScoutLogger(scout_id, socketio)
        logger.log(f"Failed to start scout session: {str(e)}", "error")
    finally:
        # Update active sessions
        if scout_id in active_sessions:
            active_sessions[scout_id]["status"] = "completed"

@app.route('/')
def index():
    """Main web interface."""
    return render_template('index.html')

@app.route('/api/start_scout', methods=['POST'])
def start_scout():
    """API endpoint to start a scout session."""
    try:
        data = request.get_json()
        search_term = data.get('search_term', '').strip()
        max_urls = int(data.get('max_urls', 10))
        time_limit = int(data.get('time_limit_seconds', 300))
        
        if not search_term:
            return jsonify({"error": "Search term is required"}), 400
        
        # Generate unique session ID for this web session
        scout_id = f"web-{uuid.uuid4().hex[:8]}"
        
        # Start scout in background thread
        thread = threading.Thread(
            target=run_scout_async,
            args=(scout_id, search_term, max_urls, time_limit)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            "scout_id": scout_id,
            "message": "Scout session started",
            "search_term": search_term
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scout/<scout_id>')
def get_scout_status(scout_id):
    """Get scout session status."""
    try:
        # Check if this is a web session ID and get the actual scout ID
        if scout_id in active_sessions:
            actual_scout_id = active_sessions[scout_id].get("scout_id", scout_id)
            session_obj = scout_service.get_session(actual_scout_id)
        else:
            session_obj = scout_service.get_session(scout_id)
            
        if session_obj:
            return jsonify({
                "scout_id": session_obj.scout_id,
                "status": session_obj.status.value,
                "search_term": session_obj.search_term,
                "visited_urls": session_obj.visited_urls,
                "created_at": session_obj.created_at.isoformat(),
                "completed_at": session_obj.completed_at.isoformat() if session_obj.completed_at else None,
                "error_message": session_obj.error_message
            })
        else:
            return jsonify({"error": "Session not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scout/<scout_id>/urls')
def get_scout_urls(scout_id):
    """Get URLs visited by scout session."""
    try:
        urls = scout_service.get_session_urls(scout_id)
        return jsonify({"scout_id": scout_id, "urls": urls})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scout/<scout_id>/summary')
def get_scout_summary(scout_id):
    """Get summary for scout session."""
    try:
        summary = scout_service.get_summary(scout_id)
        if summary:
            return jsonify(summary)
        else:
            return jsonify({"error": "Summary not available"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scouts')
def list_scouts():
    """List all scout sessions."""
    try:
        sessions = scout_service.list_sessions(limit=50)
        return jsonify([{
            "scout_id": s.scout_id,
            "search_term": s.search_term,
            "status": s.status.value,
            "created_at": s.created_at.isoformat(),
            "visited_urls_count": len(s.visited_urls)
        } for s in sessions])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection."""
    print(f"Client connected: {request.sid}")

@socketio.on('join_session')
def handle_join_session(data):
    """Join a scout session room for real-time updates."""
    scout_id = data.get('scout_id')
    if scout_id:
        socketio.join_room(scout_id)
        print(f"Client joined session: {scout_id}")

@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection."""
    print(f"Client disconnected: {request.sid}")

if __name__ == '__main__':
    # Set up logging
    logger = setup_logging()
    
    logger.info("🌐 Starting ScoutAI Web Interface...")
    logger.info("📖 Web Interface: http://localhost:5000")
    logger.info("🔌 API Documentation: http://localhost:8003/docs")
    
    # Use simple server for production
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True) 