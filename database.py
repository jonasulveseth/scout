import sqlite3
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from models import ScoutSession, ScoutStatus
from config import config

class ScoutDatabase:
    """Database layer for storing scout session metadata."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.SCOUT_DB_PATH
        self._init_database()
    
    def _init_database(self):
        """Initialize the database with required tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create scout_sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scout_sessions (
                    scout_id TEXT PRIMARY KEY,
                    search_term TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    completed_at TEXT,
                    visited_urls TEXT,
                    max_urls INTEGER NOT NULL,
                    time_limit_seconds INTEGER NOT NULL,
                    error_message TEXT,
                    iterations TEXT,
                    optimized_search_term TEXT,
                    search_strategy TEXT,
                    ai_summary TEXT
                )
            """)
            
            # Add new columns if they don't exist (for existing databases)
            try:
                cursor.execute("ALTER TABLE scout_sessions ADD COLUMN iterations TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists
            
            try:
                cursor.execute("ALTER TABLE scout_sessions ADD COLUMN optimized_search_term TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists
            
            try:
                cursor.execute("ALTER TABLE scout_sessions ADD COLUMN search_strategy TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists
            
            try:
                cursor.execute("ALTER TABLE scout_sessions ADD COLUMN ai_summary TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists
            
            conn.commit()
    
    def create_session(self, session: ScoutSession) -> bool:
        """Create a new scout session in the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO scout_sessions 
                    (scout_id, search_term, status, created_at, started_at, completed_at, 
                     visited_urls, max_urls, time_limit_seconds, error_message, iterations, optimized_search_term, search_strategy, ai_summary)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    session.scout_id,
                    session.search_term,
                    session.status.value,
                    session.created_at.isoformat(),
                    session.started_at.isoformat() if session.started_at else None,
                    session.completed_at.isoformat() if session.completed_at else None,
                    json.dumps(session.visited_urls),
                    session.max_urls,
                    session.time_limit_seconds,
                    session.error_message,
                    json.dumps(session.iterations),
                    session.optimized_search_term,
                    session.search_strategy,
                    session.ai_summary
                ))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"Error creating session: {e}")
            return False
    
    def get_session(self, scout_id: str) -> Optional[ScoutSession]:
        """Retrieve a scout session by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT scout_id, search_term, status, created_at, started_at, completed_at,
                           visited_urls, max_urls, time_limit_seconds, error_message, iterations, optimized_search_term, search_strategy, ai_summary
                    FROM scout_sessions WHERE scout_id = ?
                """, (scout_id,))
                
                row = cursor.fetchone()
                if row:
                    return ScoutSession(
                        scout_id=row[0],
                        search_term=row[1],
                        status=ScoutStatus(row[2]),
                        created_at=datetime.fromisoformat(row[3]),
                        started_at=datetime.fromisoformat(row[4]) if row[4] else None,
                        completed_at=datetime.fromisoformat(row[5]) if row[5] else None,
                        visited_urls=json.loads(row[6]) if row[6] else [],
                        max_urls=row[7],
                        time_limit_seconds=row[8],
                        error_message=row[9],
                        iterations=json.loads(row[10]) if row[10] else [],
                        optimized_search_term=row[11],
                        search_strategy=row[12],
                        ai_summary=row[13]
                    )
                return None
        except Exception as e:
            print(f"Error retrieving session: {e}")
            return None
    
    def update_session(self, session: ScoutSession) -> bool:
        """Update an existing scout session."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    UPDATE scout_sessions SET
                    status = ?, started_at = ?, completed_at = ?, visited_urls = ?, error_message = ?, 
                    iterations = ?, optimized_search_term = ?, search_strategy = ?, ai_summary = ?
                    WHERE scout_id = ?
                """, (
                    session.status.value,
                    session.started_at.isoformat() if session.started_at else None,
                    session.completed_at.isoformat() if session.completed_at else None,
                    json.dumps(session.visited_urls),
                    session.error_message,
                    json.dumps(session.iterations),
                    session.optimized_search_term,
                    session.search_strategy,
                    session.ai_summary,
                    session.scout_id
                ))
                
                conn.commit()
                return True
        except Exception as e:
            print(f"Error updating session: {e}")
            return False
    
    def list_sessions(self, limit: int = 100) -> List[ScoutSession]:
        """List all scout sessions, ordered by creation date."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT scout_id, search_term, status, created_at, started_at, completed_at,
                           visited_urls, max_urls, time_limit_seconds, error_message, iterations, optimized_search_term, search_strategy, ai_summary
                    FROM scout_sessions ORDER BY created_at DESC LIMIT ?
                """, (limit,))
                
                sessions = []
                for row in cursor.fetchall():
                    sessions.append(ScoutSession(
                        scout_id=row[0],
                        search_term=row[1],
                        status=ScoutStatus(row[2]),
                        created_at=datetime.fromisoformat(row[3]),
                        started_at=datetime.fromisoformat(row[4]) if row[4] else None,
                        completed_at=datetime.fromisoformat(row[5]) if row[5] else None,
                        visited_urls=json.loads(row[6]) if row[6] else [],
                        max_urls=row[7],
                        time_limit_seconds=row[8],
                        error_message=row[9],
                        iterations=json.loads(row[10]) if row[10] else [],
                        optimized_search_term=row[11],
                        search_strategy=row[12],
                        ai_summary=row[13]
                    ))
                
                return sessions
        except Exception as e:
            print(f"Error listing sessions: {e}")
            return []
    
    def delete_session(self, scout_id: str) -> bool:
        """Delete a scout session from the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("DELETE FROM scout_sessions WHERE scout_id = ?", (scout_id,))
                
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting session: {e}")
            return False

# Global database instance
db = ScoutDatabase() 