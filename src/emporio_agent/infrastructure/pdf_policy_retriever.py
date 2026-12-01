"""Manual de políticas: PDF -> seções numeradas -> busca lexical BM25.

Por que BM25 e não embeddings: o manual tem 8 páginas e vocabulário próprio (PIX, boleto, Jadlog,
arrependimento). Busca lexical com radical e sem acento acerta essas palavras, é determinística,
testável, não chama serviço externo e roda em milissegundos. Embeddings entram quando o acervo crescer.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

from emporio_agent.application.ports import PolicySection
from emporio_agent.domain.text_matching import stem, strip_invisible, tokens

SECTION_HEADING = re.compile(r"^(\d{1,2}(?:\.\d{1,2})?)\.?\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ][^\n]{2,80})$", re.M)
PAGE_NOISE = re.compile(r"^(Empório da Música Manual de Políticas e Procedimentos|Página \d+)\s*$", re.M)
BM25_K1, BM25_B = 1.5, 0.75
# Radical por prefixo: "arrependi" e "arrependimento" viram "arrep"; "devolver" e "devolução", "devol".
TERM_PREFIX = 5
TITLE_BOOST = 2
MIN_SECTION_CHARS = 40  # seção que é só título (5, 6, 8) não serve de resposta


class PolicyDocumentError(ValueError):
    """PDF do manual ausente ou sem seções reconhecíveis."""


def extract_sections(pdf_path: Path) -> list[PolicySection]:
    if not pdf_path.is_file():
        raise PolicyDocumentError(f"Manual não encontrado: {pdf_path}")
    text = "\n".join(page.extract_text() or "" for page in PdfReader(str(pdf_path)).pages)
    text = PAGE_NOISE.sub("", strip_invisible(text))
    matches, seen = [], set()
    for match in SECTION_HEADING.finditer(text):
        # Item de lista numerada ("5. Fechamento: ...") não é seção: tem dois-pontos ou repete o número.
        if ":" in match.group(2) or match.group(1) in seen:
            continue
        seen.add(match.group(1))
        matches.append(match)
    if not matches:
        raise PolicyDocumentError("Nenhuma seção numerada encontrada no manual.")
    sections = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = re.sub(r"[ \t]+", " ", text[match.end():end]).strip()
        body = re.sub(r"\n{2,}", "\n", body)
        sections.append(PolicySection(match.group(1), match.group(2).strip(), body))
    return sections


def _terms(text: str) -> list[str]:
    return [stem(token)[:TERM_PREFIX] for token in tokens(text)]


class BM25PolicyRetriever:
    def __init__(self, sections: list[PolicySection], synonyms: dict[str, str] | None = None) -> None:
        self._sections = sections
        self._synonyms = synonyms or {}
        self._docs = [Counter(_terms(s.title) * TITLE_BOOST + _terms(s.text)) for s in sections]
        self._lengths = [sum(doc.values()) for doc in self._docs]
        self._avg_length = sum(self._lengths) / max(len(self._lengths), 1)
        frequency = Counter(term for doc in self._docs for term in doc)
        total = len(self._docs)
        self._idf = {t: math.log(1 + (total - n + 0.5) / (n + 0.5)) for t, n in frequency.items()}

    @classmethod
    def from_pdf(cls, pdf_path: Path, synonyms: dict[str, str] | None = None) -> BM25PolicyRetriever:
        return cls(extract_sections(pdf_path), synonyms)

    def _expand(self, query: str) -> list[str]:
        expanded = _terms(query)
        for token in tokens(query):
            expanded += _terms(self._synonyms.get(token, ""))
        return expanded

    def search(self, query: str, limit: int = 3) -> list[PolicySection]:
        terms = self._expand(query)
        scored = []
        for section, doc, length in zip(self._sections, self._docs, self._lengths):
            if len(section.text) < MIN_SECTION_CHARS:
                continue
            score = 0.0
            for term in terms:
                hits = doc.get(term, 0)
                if hits:
                    norm = hits + BM25_K1 * (1 - BM25_B + BM25_B * length / self._avg_length)
                    score += self._idf[term] * hits * (BM25_K1 + 1) / norm
            if score > 0:
                scored.append(PolicySection(section.section_id, section.title, section.text, round(score, 3)))
        scored.sort(key=lambda s: -s.score)
        return scored[:limit]

    @property
    def sections(self) -> list[PolicySection]:
        return list(self._sections)
