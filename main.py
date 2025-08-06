from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import asyncio

from models import ScoutRequest, ScoutResponse, ScoutSession, ScoutSummary
from scout_service import scout_service
from config import config

app = FastAPI(
    title="ScoutAI API",
    description="AI-driven information scouting service",
    version="1.0.0"
)

@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    print(f"ScoutAI API starting on {config.API_HOST}:{config.API_PORT}")
    print(f"Brain API URL: {config.BRAIN_API_URL}")

@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "ScoutAI",
        "version": "1.0.0",
        "description": "AI-driven information scouting service",
        "brain_api_url": config.BRAIN_API_URL
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    health_status = scout_service.health_check()
    return {
        "status": "healthy" if all(health_status.values()) else "unhealthy",
        "components": health_status
    }

@app.post("/scout")
async def create_scout(request: ScoutRequest, background_tasks: BackgroundTasks):
    """Create and start a new scout session."""
    try:
        # Create the session
        session = scout_service.create_session(request)
        
        # Start scouting in background
        background_tasks.add_task(scout_service.start_scouting, session.scout_id)
        
        return ScoutResponse(
            scout_id=session.scout_id,
            status=session.status,
            message=f"Scout session created and started. Searching for: {request.search_term}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/scout/{scout_id}")
async def get_scout(scout_id: str):
    """Get scout session details."""
    print(f"API: Getting session {scout_id}")
    session = scout_service.get_session(scout_id)
    if not session:
        raise HTTPException(status_code=404, detail="Scout session not found")
    
    # Debug: Print session data
    session_dict = session.model_dump()
    print(f"API: Session has {len(session_dict)} fields")
    print(f"API: Has ai_summary: {'ai_summary' in session_dict}")
    print(f"API: ai_summary length: {len(session_dict.get('ai_summary', ''))}")
    
    # Debug: Print all fields
    print(f"API: All fields: {list(session_dict.keys())}")
    
    return session

@app.get("/scout/{scout_id}/urls")
async def get_scout_urls(scout_id: str):
    """Get all URLs visited in a scout session."""
    urls = scout_service.get_session_urls(scout_id)
    if urls is None:
        raise HTTPException(status_code=404, detail="Scout session not found")
    return {"scout_id": scout_id, "urls": urls}

@app.get("/scout/{scout_id}/summary")
async def get_scout_summary(scout_id: str, question: Optional[str] = None):
    """Get a summary for a scout session."""
    summary = scout_service.get_summary(scout_id, question)
    if not summary:
        raise HTTPException(
            status_code=404, 
            detail="Summary not available. Make sure the session is completed and Brain API is accessible."
        )
    return summary

@app.delete("/scout/{scout_id}")
async def delete_scout(scout_id: str):
    """Delete a scout session and its Brain collection."""
    success = scout_service.delete_session(scout_id)
    if not success:
        raise HTTPException(status_code=404, detail="Scout session not found")
    return {"message": f"Scout session {scout_id} deleted successfully"}

@app.post("/scout/{scout_id}/stop")
async def stop_scout(scout_id: str):
    """Stop an active scout session."""
    success = scout_service.stop_session(scout_id)
    if not success:
        raise HTTPException(status_code=404, detail="Active scout session not found")
    return {"message": f"Scout session {scout_id} stopped successfully"}

@app.get("/scouts")
async def list_scouts(limit: int = 100):
    """List all scout sessions."""
    sessions = scout_service.list_sessions(limit)
    return sessions

@app.get("/brain/collections")
async def list_brain_collections():
    """List all collections in Brain."""
    from brain_client import brain_client
    collections = brain_client.list_collections()
    return {"collections": collections}

@app.get("/brain/health")
async def brain_health():
    """Check Brain API health."""
    from brain_client import brain_client
    is_healthy = brain_client.health_check()
    return {"healthy": is_healthy}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True
    ) 