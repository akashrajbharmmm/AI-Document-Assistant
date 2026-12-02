from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.prompts.qa_prompt import NOT_FOUND_MESSAGE

# Step 1: follow-up question ko standalone question banane ka prompt
CONDENSE_SYSTEM_PROMPT = """Given the chat history and the latest user question, \
rewrite the latest question so it can be understood on its own, without the chat history.
- Replace words like "it", "that", "the first one" with what they refer to.
- Do NOT answer the question.
- If the question is already clear on its own, return it unchanged.
- Return only the rewritten question, nothing else."""

condense_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", CONDENSE_SYSTEM_PROMPT),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}"),
    ]
)

# Step 2: answer prompt (context + chat history + question)
CHAT_QA_SYSTEM_PROMPT = """You are a helpful document assistant having a conversation with a user.
Answer the user's latest question using ONLY the document context below.
Use the chat history only to understand what the user is referring to.

Rules:
- If the answer is not present in the context, reply exactly: "{not_found}"
- Do not use outside knowledge and do not guess.
- Keep the answer clear and concise.
- If useful, mention the page number from the context labels.

Context:
{{context}}"""

chat_qa_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", CHAT_QA_SYSTEM_PROMPT.format(not_found=NOT_FOUND_MESSAGE)),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}"),
    ]
)