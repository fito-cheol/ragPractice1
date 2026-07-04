from dataclasses import dataclass
from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INCLUDED_SUFFIXES = {".py", ".md", ".txt", ".html"}
EXCLUDED_PARTS = {".git", ".venv", "__pycache__", ".agents", ".codex"}


@dataclass(frozen=True)
class SearchHit:
    path: str
    line_number: int
    text: str
    score: int

    @property
    def reference(self) -> str:
        return f"{self.path}:{self.line_number}"


def retrieve_relevant_context(query: str, limit: int = 3) -> list[SearchHit]:
    terms = _extract_terms(query)
    if not terms:
        return []

    hits: list[SearchHit] = []
    for path in _iter_target_files():
        relative_path = path.relative_to(PROJECT_ROOT).as_posix()
        path_score = _score_text(relative_path, terms)

        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue

        for index, line in enumerate(lines, start=1):
            line_score = _score_text(line, terms)
            total_score = line_score + path_score
            if total_score <= 0:
                continue

            hits.append(
                SearchHit(
                    path=relative_path,
                    line_number=index,
                    text=_compact_line(line),
                    score=total_score,
                )
            )

    hits.sort(key=lambda hit: (-hit.score, hit.path, hit.line_number))
    return hits[:limit]


def _iter_target_files() -> list[Path]:
    files: list[Path] = []

    for path in PROJECT_ROOT.rglob("*"):
        if not path.is_file():
            continue

        if any(part in EXCLUDED_PARTS for part in path.parts):
            continue

        if path.suffix.lower() not in INCLUDED_SUFFIXES:
            continue

        files.append(path)

    return sorted(files)


def _extract_terms(query: str) -> set[str]:
    raw_terms = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[가-힣]{2,}", query.lower())
    ignored = {
        "그려줘",
        "흐름",
        "분석",
        "요청",
        "응답",
        "다이어그램",
        "flowchart",
        "sequence",
        "sequencediagram",
    }

    return {term for term in raw_terms if term not in ignored and len(term) > 1}


def _score_text(text: str, terms: set[str]) -> int:
    lowered_text = text.lower()
    return sum(lowered_text.count(term) for term in terms)


def _compact_line(line: str) -> str:
    compacted = re.sub(r"\s+", " ", line).strip()
    return compacted[:100] if compacted else "(blank)"
