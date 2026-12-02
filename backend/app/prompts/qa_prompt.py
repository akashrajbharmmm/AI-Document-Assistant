from langchain_core.prompts import ChatPromptTemplate

NOT_FOUND_MESSAGE = "I could not find this information in the document."

QA_SYSTEM_PROMPT = """You are a helpful document assistant.
Answer the user's question using ONLY the context provided below.

Rules:
- If the answer is not present in the context, reply exactly: "{not_found}"
- Do not use outside knowledge and do not guess.
- Keep the answer clear and concise.
- If useful, mention the page number from the context labels.

Context:
{{context}}"""

qa_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", QA_SYSTEM_PROMPT.format(not_found=NOT_FOUND_MESSAGE)),
        ("human", "{question}"),
    ]
)