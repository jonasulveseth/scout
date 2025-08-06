import requests
import json
from typing import List, Dict, Any, Optional
from models import BrainIngestRequest, BrainQueryRequest, BrainQueryResponse
from config import config

class BrainClient:
    """Client for interacting with the Brain API."""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or config.BRAIN_API_URL
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None) -> requests.Response:
        """Make a request to the Brain API."""
        url = f"{self.base_url}{endpoint}"
        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=data)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data)
            elif method.upper() == "DELETE":
                response = self.session.delete(url)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            print(f"Brain API request failed: {e}")
            raise
    
    def create_collection(self, collection_id: str) -> bool:
        """Create a new collection in Brain."""
        try:
            response = self._make_request("POST", "/collections", {
                "customer_id": collection_id
            })
            return response.status_code == 200 or response.status_code == 201
        except Exception as e:
            print(f"Failed to create collection {collection_id}: {e}")
            return False
    
    def delete_collection(self, collection_id: str) -> bool:
        """Delete a collection from Brain."""
        try:
            response = self._make_request("DELETE", f"/collections/{collection_id}")
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to delete collection {collection_id}: {e}")
            return False
    
    def list_collections(self) -> List[str]:
        """List all collections in Brain."""
        try:
            response = self._make_request("GET", "/collections")
            data = response.json()
            return data.get("collections", [])
        except Exception as e:
            print(f"Failed to list collections: {e}")
            return []
    
    def ingest_content(self, scout_id: str, content: str, metadata: Dict[str, Any] = None) -> bool:
        """Ingest content into Brain for a specific scout session."""
        try:
            # Use scout_id directly as collection_id since it already has the scout- prefix
            collection_id = scout_id
            
            # Create collection if it doesn't exist
            self.create_collection(collection_id)
            
            # Prepare ingest request
            ingest_request = BrainIngestRequest(
                customer_id=collection_id,
                content=content,
                metadata=metadata or {}
            )
            
            response = self._make_request("POST", "/ingest", ingest_request.dict())
            return response.status_code == 200
        except Exception as e:
            print(f"Failed to ingest content for scout {scout_id}: {e}")
            return False
    
    def query_brain(self, scout_id: str, question: str, n_results: int = 5) -> Optional[BrainQueryResponse]:
        """Query Brain for information about a scout session."""
        try:
            # Use scout_id directly as collection_id since it already has the scout- prefix
            collection_id = scout_id
            
            query_request = BrainQueryRequest(
                customer_id=collection_id,
                question=question,
                n_results=n_results
            )
            
            response = self._make_request("POST", "/query", query_request.dict())
            data = response.json()
            
            return BrainQueryResponse(
                answer=data.get("answer", ""),
                sources=data.get("sources", []),
                metadata=data.get("metadata", {})
            )
        except Exception as e:
            print(f"Failed to query Brain for scout {scout_id}: {e}")
            return None
    
    def get_summary(self, scout_id: str, question: str = None) -> Optional[BrainQueryResponse]:
        """Get a summary for a scout session."""
        if question is None:
            question = config.SUMMARY_QUESTION
        
        return self.query_brain(scout_id, question)
    
    def health_check(self) -> bool:
        """Check if Brain API is available."""
        try:
            response = self._make_request("GET", "/health")
            return response.status_code == 200
        except Exception:
            return False

# Global Brain client instance
brain_client = BrainClient() 