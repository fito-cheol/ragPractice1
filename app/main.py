from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import DiagramRequest, DiagramResponse
from app.services.mermaid_generator import generate_diagram_from_query


app = FastAPI(title="AI Architecture Diagram Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/generate-diagram", response_model=DiagramResponse)
def generate_diagram(request: DiagramRequest) -> DiagramResponse:
    result = generate_diagram_from_query(request.query)

    return DiagramResponse(
        mermaid_code=result.mermaid_code,
        summary=result.summary,
        warnings=result.warnings,
    )
