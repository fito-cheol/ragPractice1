from pydantic import BaseModel, Field


class DiagramRequest(BaseModel):
    query: str = Field(..., min_length=1)


class DiagramResponse(BaseModel):
    mermaid_code: str
    summary: str
    warnings: list[str] = Field(default_factory=list)
