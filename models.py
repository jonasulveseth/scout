from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ScoutStatus(str, Enum):
    """Status enum for scout sessions."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"

class ScoutRequest(BaseModel):
    """Request model for starting a new scout session."""
    search_term: str = Field(..., description="The search term to scout for")
    max_urls: Optional[int] = Field(None, description="Maximum number of URLs to visit")
    time_limit_seconds: Optional[int] = Field(None, description="Time limit for the scout session")

from pydantic import BaseModel, Field, ConfigDict

class ScoutSession(BaseModel):
    """Model representing a scout session."""
    model_config = ConfigDict(extra='allow', exclude_none=False)
    
    scout_id: str = Field(..., description="Unique scout session ID")
    search_term: str = Field(..., description="Original search term")
    status: ScoutStatus = Field(..., description="Current status of the session")
    created_at: datetime = Field(..., description="When the session was created")
    started_at: Optional[datetime] = Field(None, description="When the session started")
    completed_at: Optional[datetime] = Field(None, description="When the session completed")
    visited_urls: List[str] = Field(default_factory=list, description="List of visited URLs")
    max_urls: int = Field(..., description="Maximum URLs to visit")
    time_limit_seconds: int = Field(..., description="Time limit in seconds")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    iterations: List[Dict[str, Any]] = Field(default_factory=list, description="Search iterations with terms used")
    optimized_search_term: Optional[str] = Field(None, description="AI-optimized search term")
    search_strategy: Optional[str] = Field(None, description="AI-generated search strategy")
    ai_summary: Optional[str] = Field(None, description="AI-generated summary of all collected information")

class ScoutResponse(BaseModel):
    """Response model for scout session creation."""
    scout_id: str = Field(..., description="Unique scout session ID")
    status: ScoutStatus = Field(..., description="Current status")
    message: str = Field(..., description="Response message")

class ScoutSummary(BaseModel):
    """Model for scout summary from Brain."""
    scout_id: str = Field(..., description="Scout session ID")
    summary: str = Field(..., description="Generated summary")
    sources: List[str] = Field(default_factory=list, description="Source URLs used")
    generated_at: datetime = Field(..., description="When summary was generated")

class BrainIngestRequest(BaseModel):
    """Request model for Brain ingest API."""
    customer_id: str = Field(..., description="Customer/collection ID")
    content: str = Field(..., description="Content to ingest")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata for the content")

class BrainQueryRequest(BaseModel):
    """Request model for Brain query API."""
    customer_id: str = Field(..., description="Customer/collection ID")
    question: str = Field(..., description="Question to ask")
    n_results: int = Field(default=5, description="Number of results to return")

class BrainQueryResponse(BaseModel):
    """Response model for Brain query API."""
    answer: str = Field(..., description="Generated answer")
    sources: List[str] = Field(default_factory=list, description="Source documents")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata") 