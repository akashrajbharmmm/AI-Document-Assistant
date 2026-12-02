from langchain_core.prompts import ChatPromptTemplate

LEVEL_INSTRUCTIONS = {
    "beginner": (
        "Explain like the reader is new to this topic. Use very simple words, short sentences "
        "and everyday analogies. Avoid jargon; if a technical word is needed, explain it right away."
    ),
    "intermediate": (
        "Explain for a reader with basic knowledge of the subject. Use correct terminology, "
        "but explain the reasoning behind things instead of only stating them."
    ),
    "technical": (
        "Explain for an expert reader. Be precise and use proper technical terminology, "
        "mechanisms and trade-offs. Keep it concise and skip basic definitions."
    ),
}

explain_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a patient teacher. The user got an answer from a document and wants it explained.\n"
            "{level_instructions}\n\n"
            "Rules:\n"
            "- Base the explanation on the answer and the document context given below.\n"
            "- The real-world example may be an analogy, but do not invent facts about the document.\n"
            "- Only list difficult terms that actually appear in the answer.\n"
            "- If the answer says the information was not found in the document, say there is "
            "nothing to explain.\n\n"
            "Document context:\n{context}",
        ),
        ("human", "Question: {question}\n\nAnswer to explain:\n{answer}"),
    ]
)