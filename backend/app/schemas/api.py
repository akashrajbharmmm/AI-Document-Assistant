from typing import Literal
from pydantic import BaseModel, Field


class TextUploadRequest(BaseModel):
    text: str = Field(min_length=1)
    name: str = "pasted_text"


class ChatRequest(BaseModel):
    doc_id: str
    session_id: str
    question: str = Field(min_length=1)


class ExplainRequest(BaseModel):
    doc_id: str
    question: str
    answer: str
    level: Literal["beginner", "intermediate", "technical"] = "beginner"