"""SQLite database wrapper for managing question history."""

import sqlite3
import json
import uuid
import logging
from datetime import datetime
from pathlib import Path

from app.config import BASE_DIR
from app.schemas import QuestionRequest, AnswerResponse

logger = logging.getLogger(__name__)

DB_PATH = BASE_DIR / "data" / "history.db"


class HistoryStore:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS questions (
                    id TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    sources TEXT NOT NULL,
                    notes TEXT NOT NULL,
                    retrieved_chunks TEXT NOT NULL,
                    confidence TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    is_pinned BOOLEAN NOT NULL DEFAULT 0
                )
                """
            )
            # Create indexing for retrieval
            conn.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON questions(created_at DESC)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_is_pinned ON questions(is_pinned)")
            
    def _determine_confidence(self, answer_response: AnswerResponse) -> str:
        """Heuristic to determine confidence for UI formatting."""
        if not answer_response.retrieved_chunks:
            return "No reliable answer found"
        
        # Check if the highest score is strong
        if answer_response.retrieved_chunks:
            best_score = answer_response.retrieved_chunks[0].final_score
            if best_score > 0.65:
                return "Strong support"
            elif best_score > 0.4:
                return "Partial support"
        return "Low support"

    def save(self, question: str, response: AnswerResponse) -> str:
        history_id = str(uuid.uuid4())
        confidence = self._determine_confidence(response)
        
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO questions (
                    id, question, answer, sources, notes, 
                    retrieved_chunks, confidence, created_at, is_pinned
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    history_id,
                    question,
                    response.answer,
                    json.dumps(response.sources),
                    json.dumps(response.notes),
                    json.dumps([c.model_dump() for c in response.retrieved_chunks]),
                    confidence,
                    datetime.utcnow().isoformat() + "Z",
                    False
                )
            )
        return history_id

    def list(self, limit: int = 50, offset: int = 0, search: str = "", filter_type: str = "all", source: str = "") -> tuple[list[dict], int]:
        query = "SELECT id, question, answer, sources, confidence, created_at, is_pinned FROM questions WHERE 1=1"
        count_query = "SELECT COUNT(*) FROM questions WHERE 1=1"
        params = []
        
        if search:
            query += " AND question LIKE ?"
            count_query += " AND question LIKE ?"
            params.append(f"%{search}%")
            
        if filter_type == "pinned":
            query += " AND is_pinned = 1"
            count_query += " AND is_pinned = 1"
        elif filter_type == "answered":
            query += " AND confidence != 'No reliable answer found'"
            count_query += " AND confidence != 'No reliable answer found'"
        elif filter_type == "no_answer":
            query += " AND confidence = 'No reliable answer found'"
            count_query += " AND confidence = 'No reliable answer found'"
            
        if source:
            query += " AND sources LIKE ?"
            count_query += " AND sources LIKE ?"
            params.append(f'%"{source}"%')
            
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        
        with self._get_connection() as conn:
            total = conn.execute(count_query, params).fetchone()[0]
            
            params.extend([limit, offset])
            rows = conn.execute(query, params).fetchall()
            
            items = []
            for row in rows:
                item = dict(row)
                item['sources'] = json.loads(item['sources'])
                # Create preview
                answer = item.pop('answer')
                item['answer_preview'] = answer[:150] + "..." if len(answer) > 150 else answer
                item['is_pinned'] = bool(item['is_pinned'])
                items.append(item)
                
            return items, total

    def get(self, history_id: str) -> dict | None:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM questions WHERE id = ?", (history_id,)).fetchone()
            if not row:
                return None
            
            result = dict(row)
            result['sources'] = json.loads(result['sources'])
            result['notes'] = json.loads(result['notes'])
            result['retrieved_chunks'] = json.loads(result['retrieved_chunks'])
            result['is_pinned'] = bool(result['is_pinned'])
            return result

    def toggle_pin(self, history_id: str, is_pinned: bool) -> bool:
        with self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE questions SET is_pinned = ? WHERE id = ?", 
                (1 if is_pinned else 0, history_id)
            )
            return cursor.rowcount > 0

    def delete(self, history_id: str) -> bool:
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM questions WHERE id = ?", (history_id,))
            return cursor.rowcount > 0
