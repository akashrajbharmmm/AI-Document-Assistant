from pydantic import BaseModel, Field


class Definition(BaseModel):
    term: str = Field(description="The technical term or keyword")
    meaning: str = Field(description="Simple definition as given in the document")


class SectionSummary(BaseModel):
    title: str = Field(description="Section or chapter title (or a topic name if none exists)")
    summary: str = Field(description="2-3 sentence summary of this section")


class DocumentSummary(BaseModel):
    overview: str = Field(description="Complete summary of the document in one or two paragraphs")
    important_points: list[str] = Field(description="5-10 most important points from the document")
    key_takeaways: list[str] = Field(description="3-5 main lessons or conclusions")
    definitions: list[Definition] = Field(
        default_factory=list,
        description="Important terms defined or used in the document. Empty list if none.",
    )
    sections: list[SectionSummary] = Field(
        default_factory=list,
        description="Section-wise summary where the document has clear sections. Empty list if none.",
    )