"""Histórico de conversa em SQLite: sobrevive a reinício do processo e retoma a conversa pelo session_id.

Faz sentido para atendimento por mensagem: o cliente volta horas depois ("e aquele violão?") e o
agente precisa lembrar. SQLite basta para um protótipo de uma loja; a porta permite trocar por Postgres.
"""
from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

from emporio_agent.application.ports import ChatTurn

SCHEMA = """CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('customer', 'assistant')),
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_messages_session ON messages (session_id, id);"""


class SqliteConversationStore:
    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(str(db_path), check_same_thread=False)
        self._connection.executescript(SCHEMA)
        self._lock = threading.Lock()

    def append(self, session_id: str, role: str, text: str) -> None:
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._lock, self._connection:
            self._connection.execute("INSERT INTO messages (session_id, role, text, created_at) VALUES (?, ?, ?, ?)",
                                     (session_id, role, text, stamp))

    def history(self, session_id: str, limit: int = 20) -> list[ChatTurn]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT role, text, created_at FROM messages WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session_id, limit)).fetchall()
        return [ChatTurn(role, text, created_at) for role, text, created_at in reversed(rows)]
