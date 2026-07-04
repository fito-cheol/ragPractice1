from dataclasses import dataclass, field
from html import escape
import re

from app.services.context_retriever import SearchHit, retrieve_relevant_context


SUPPORTED_DIAGRAM_TYPES = {"flowchart", "sequence"}
SEQUENCE_KEYWORDS = ("sequence", "시퀀스", "api", "호출", "요청", "응답", "client", "server")


@dataclass(frozen=True)
class DiagramResult:
    mermaid_code: str
    diagram_type: str
    summary: str
    warnings: list[str] = field(default_factory=list)


def generate_diagram_from_query(query: str) -> DiagramResult:
    normalized_query = query.strip()

    if not normalized_query:
        return _fallback_result(["질문이 비어 있어 fallback 다이어그램을 반환했습니다."])

    try:
        diagram_type = choose_diagram_type(normalized_query)
        safe_query = sanitize_mermaid_text(normalized_query)
        context_hits = retrieve_relevant_context(normalized_query)
        context_label = build_context_label(context_hits)

        if diagram_type == "sequence":
            mermaid_code = _generate_sequence_diagram(safe_query, context_label)
            summary = "요청 흐름을 sequenceDiagram으로 구성했습니다."
        else:
            mermaid_code = _generate_flowchart(safe_query, context_label)
            summary = "요청 처리 흐름을 flowchart TD로 구성했습니다."

        validate_mermaid_code(mermaid_code)
        warnings = ["현재는 LLM 호출 전 단계의 규칙 기반 mock 응답입니다."]
        warnings.extend(build_context_warnings(context_hits))

        return DiagramResult(
            mermaid_code=mermaid_code,
            diagram_type=diagram_type,
            summary=summary,
            warnings=warnings,
        )
    except Exception as error:
        return _fallback_result([f"Mermaid 생성 실패: {error}"])


def choose_diagram_type(query: str) -> str:
    lowered_query = query.lower()

    if any(keyword in lowered_query for keyword in SEQUENCE_KEYWORDS):
        return "sequence"

    return "flowchart"


def sanitize_mermaid_text(value: str) -> str:
    without_tags = re.sub(r"<[^>]*>", "", value)
    single_line = re.sub(r"\s+", " ", without_tags).strip()
    escaped = escape(single_line, quote=True)

    return escaped[:120] if escaped else "내용 없음"


def build_context_label(hits: list[SearchHit]) -> str:
    if not hits:
        return "관련 코드/문서 없음"

    references = ", ".join(hit.reference for hit in hits[:3])
    return sanitize_mermaid_text(f"참조: {references}")


def build_context_warnings(hits: list[SearchHit]) -> list[str]:
    if not hits:
        return ["관련 코드/문서 검색 결과가 없습니다."]

    return [f"참조: {hit.reference} - {hit.text}" for hit in hits]


def validate_mermaid_code(mermaid_code: str) -> None:
    first_line = mermaid_code.splitlines()[0] if mermaid_code else ""

    if first_line not in {"flowchart TD", "sequenceDiagram"}:
        raise ValueError(f"지원하지 않는 Mermaid 시작 줄입니다: {first_line}")

    forbidden_tokens = ("```", "<script", "</script", "click ")
    lowered_code = mermaid_code.lower()
    if any(token in lowered_code for token in forbidden_tokens):
        raise ValueError("금지된 Mermaid 출력 형식 또는 토큰이 포함되어 있습니다.")


def _generate_flowchart(query: str, context_label: str) -> str:
    return f"""flowchart TD
    A["사용자 요청 입력"] --> B["백엔드 API 수신"]
    B --> C["요청 내용 확인"]
    C --> D{{"다이어그램 타입 결정"}}
    D -->|flowchart| E["Mermaid 11 규칙 적용"]
    E --> F["관련 코드/문서 검색"]
    F --> G["프론트엔드로 응답"]
    G --> I["브라우저에서 렌더링"]
    F --> G["브라우저에서 렌더링"]
    C -.-> H["{query}"]
    F -.-> J["{context_label}"]
"""


def _generate_sequence_diagram(query: str, context_label: str) -> str:
    return f"""sequenceDiagram
    participant User as 사용자
    participant Frontend as 프론트엔드
    participant API as FastAPI
    participant Agent as 에이전트
    User->>Frontend: 분석 요청 입력
    Frontend->>API: POST /api/generate-diagram
    API->>Agent: Mermaid 생성 요청
    Note over Agent: {query}
    Agent->>Agent: 관련 코드/문서 검색
    Note over Agent: {context_label}
    Agent-->>API: Mermaid 11 코드 반환
    API-->>Frontend: JSON 응답
    Frontend-->>User: 다이어그램 렌더링
"""


def _fallback_result(warnings: list[str]) -> DiagramResult:
    return DiagramResult(
        mermaid_code="""flowchart TD
    A["요청 수신"] --> B["다이어그램 생성 실패"]
    B --> C["입력 또는 서버 로그 확인 필요"]
""",
        diagram_type="flowchart",
        summary="fallback Mermaid 다이어그램을 반환했습니다.",
        warnings=warnings,
    )
