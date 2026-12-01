"""Fila de transbordo para a equipe humana, gravada em JSON Lines (no produto real: CRM ou helpdesk)."""
from __future__ import annotations

import json
import threading
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from emporio_agent.application.ports import HandoffRequest


class JsonlHandoffQueue:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._path = path
        self._lock = threading.Lock()

    def register(self, request: HandoffRequest) -> str:
        ticket = f"EM-{uuid.uuid4().hex[:6].upper()}"
        entry = {"ticket": ticket, "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 **asdict(request)}
        with self._lock, self._path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return ticket
