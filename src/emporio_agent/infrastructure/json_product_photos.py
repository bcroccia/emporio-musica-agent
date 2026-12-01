"""Foto ilustrativa por tipo de instrumento, lida de `data/product_photos.json`.

O catálogo não traz imagem. Cada regra liga uma categoria (e, se preciso, palavras do nome) a uma
foto de licença livre, com autoria e licença, que a interface mostra como "foto ilustrativa".
"""
from __future__ import annotations

import json
from pathlib import Path

from emporio_agent.domain.text_matching import normalize

MEDIA_PREFIX = "/media/products/"


class JsonProductPhotoResolver:
    def __init__(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        self._photos: dict[str, dict] = data.get("photos", {})
        self._rules: list[dict] = data.get("rules", [])

    def photo_for(self, name: str, category: str) -> dict | None:
        text, group = normalize(name), normalize(category)
        for rule in self._rules:
            if normalize(rule.get("category", "")) != group:
                continue
            if all(normalize(word) in text for word in rule.get("keywords", [])):
                photo = self._photos.get(rule["photo"])
                return {**photo, "url": MEDIA_PREFIX + photo["file"], "illustrative": True} if photo else None
        return None
