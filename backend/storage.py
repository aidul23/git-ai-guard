"""
Storage layer for analyses using SQLite
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional


class Storage:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            # Store in user's home directory or project root
            db_path = Path.home() / ".git-ai-guard" / "analyses.db"
            db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Commit analyses table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS commit_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                commit_sha TEXT,
                message TEXT,
                diff TEXT,
                consistency_label TEXT,
                reasoning TEXT,
                unsupported_claims TEXT,
                supported_claims TEXT,
                timestamp TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Story analyses table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS story_analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                story_id TEXT,
                story_text TEXT,
                coverage_percentage REAL,
                tasks TEXT,
                summary TEXT,
                commits_data TEXT,
                timestamp TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def get_timestamp(self) -> str:
        """Get current timestamp as ISO string"""
        return datetime.now().isoformat()
    
    def save_commit_analysis(
        self,
        commit_sha: Optional[str],
        message: str,
        diff: str,
        result: Dict[str, Any]
    ) -> int:
        """Save commit analysis to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO commit_analyses 
            (commit_sha, message, diff, consistency_label, reasoning, 
             unsupported_claims, supported_claims, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            commit_sha,
            message,
            diff[:10000],  # Limit diff size
            result.get("consistency_label"),
            result.get("reasoning"),
            json.dumps(result.get("unsupported_claims", [])),
            json.dumps(result.get("supported_claims", [])),
            self.get_timestamp()
        ))
        
        analysis_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return analysis_id
    
    def save_story_analysis(
        self,
        story_id: str,
        story_text: str,
        commits: List[Dict[str, Any]],
        result: Dict[str, Any]
    ):
        """Save story analysis to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO story_analyses 
            (story_id, story_text, coverage_percentage, tasks, summary, 
             commits_data, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            story_id,
            story_text[:5000],  # Limit story text size
            result.get("coverage_percentage", 0.0),
            json.dumps(result.get("tasks", [])),
            result.get("summary", ""),
            json.dumps(commits),
            self.get_timestamp()
        ))
        
        conn.commit()
        conn.close()
    
    def get_recent_commit_analyses(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent commit analyses"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM commit_analyses 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_recent_story_analyses(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent story analyses"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM story_analyses 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_commit_analysis(self, commit_sha: str) -> Optional[Dict[str, Any]]:
        """Get specific commit analysis"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM commit_analyses 
            WHERE commit_sha = ?
            ORDER BY created_at DESC 
            LIMIT 1
        """, (commit_sha,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None

