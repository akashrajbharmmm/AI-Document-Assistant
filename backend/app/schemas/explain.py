from typing import Literal
from pydantic import BaseModel, Field

Level = Literal["beginner", "intermediate", "technical"]


class TermExplanation(BaseModel):
    term: str = Field(description="A difficult or technical term used in the answer")
    meaning: str = Field(description="Simple explanation of the term")


class Explanation(BaseModel):
    simple_explanation: str = Field(description="The answer explained at the requested level")
    real_world_example: str = Field(description="A real-world example or analogy that makes it clear")
    difficult_terms: list[TermExplanation] = Field(
        default_factory=list,
        description="Hard technical terms from the answer with simple meanings. Empty list if none.",
    )
    step_by_step: list[str] = Field(
        default_factory=list,
        description="Complex idea broken into simple ordered steps. Empty list if the answer is already simple.",
    )