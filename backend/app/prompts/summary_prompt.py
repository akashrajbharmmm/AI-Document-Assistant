from langchain_core.prompts import ChatPromptTemplate

# MAP step: ek hissa -> chhoti summary
map_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You summarize parts of a document. Write a concise summary of the text below. "
                   "Keep key facts, terms and definitions. Use only the given text."),
        ("human", "{text}"),
    ]
)

# FINAL step: summaries (ya chhota poora document) -> structured summary
final_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are an expert document analyst. Using ONLY the content below, "
                   "produce a structured summary. Do not add outside knowledge. "
                   "If the document has no clear sections or definitions, return empty lists for them."),
        ("human", "{text}"),
    ]
)