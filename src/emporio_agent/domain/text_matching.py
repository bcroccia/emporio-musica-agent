"""Normalização de texto para busca tolerante a acento, caixa e pontuação ("violao" acha "Violão")."""
from __future__ import annotations

import re
import unicodedata

INVISIBLE_CHARS = re.compile(r"[​-‏ - ⁠-⁯﻿]")
TOKEN = re.compile(r"[a-z0-9]+")
STOPWORDS = frozenset("a o as os de da do das dos e em no na nos nas um uma para por com que qual quais".split())


def strip_invisible(text: str) -> str:
    """Remove espaços de largura zero e marcas bidi (o PDF do manual tem 39 deles nos marcadores)."""
    return INVISIBLE_CHARS.sub("", text)


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", strip_invisible(text).lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def tokens(text: str) -> list[str]:
    return [token for token in TOKEN.findall(normalize(text)) if token not in STOPWORDS]


def stem(token: str) -> str:
    """Radical grosseiro de plural: "violoes" e "violao" viram "violao"; "guitarras" vira "guitarra"."""
    if token.endswith(("oes", "aes")) and len(token) > 4:
        return token[:-3] + "ao"
    if token.endswith("s") and len(token) > 3 and not token.isdigit():
        return token[:-1]
    return token


def stems(text: str) -> set[str]:
    return {stem(token) for token in tokens(text)}


def digits(text: str) -> str:
    return re.sub(r"\D", "", text)
