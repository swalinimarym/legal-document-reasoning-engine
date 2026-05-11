from ollama import chat

def generate_answer(user_query: str, context: list, chat_history: list) -> str:
    if not context and not chat_history:
        return "I couldn't find relevant information in the documents."

    context_text = "\n\n".join([
        f"Clause: {c.get('clause_title', '')}\n{c.get('content', '')}"
        for c in context
    ])

    system = """You are a legal document assistant. 
Answer the user's question based on the clauses provided.
Be concise, direct, and cite which clause your answer is based on.
If the answer is not in the clauses, say so clearly."""

    messages = [{"role": "system", "content": system}]
    messages += chat_history.copy()

    user_content = f"Question: {user_query}"
    if context_text:
        user_content += f"\n\nRelevant clauses:\n{context_text}"

    messages.append({"role": "user", "content": user_content})

    response = chat(
        model="llama3",
        messages=messages
    )

    return response.message.content