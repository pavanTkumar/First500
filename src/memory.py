from typing import Dict, List
from datetime import datetime, timedelta

class SessionMemory:
    def __init__(self, expiry_minutes: int = 30):
        self.sessions: Dict[str, Dict] = {}
        self.expiry_minutes = expiry_minutes

    def _cleanup_expired(self):
        current_time = datetime.now()
        expired_sessions = [
            session_id for session_id, data in self.sessions.items()
            if current_time - data["last_accessed"] > timedelta(minutes=self.expiry_minutes)
        ]
        for session_id in expired_sessions:
            del self.sessions[session_id]

    def add_message(self, session_id: str, role: str, content: str):
        self._cleanup_expired()

        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "messages": [],
                "created_at": datetime.now(),
                "last_accessed": datetime.now()
            }

        self.sessions[session_id]["messages"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now()
        })
        self.sessions[session_id]["last_accessed"] = datetime.now()

    def get_messages(self, session_id: str, limit: int = 10) -> List[Dict]:
        self._cleanup_expired()

        if session_id not in self.sessions:
            return []

        self.sessions[session_id]["last_accessed"] = datetime.now()
        messages = self.sessions[session_id]["messages"]
        return [{"role": m["role"], "content": m["content"]} for m in messages[-limit:]]

    def clear_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]

session_memory = SessionMemory()
