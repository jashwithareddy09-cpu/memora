def generate_reply(client, model, customer_name, user_message, relevant_memories, recent_history):
    memory_text = "\n".join(
        f"- [{m['created_at']}] {m['summary']}" for m in relevant_memories
    ) or "No previous memories found."
    history_text = "\n".join(
        f"{m['role']}: {m['content']}" for m in recent_history
    ) or "No recent conversation."

    prompt = f"""
You are MEMORA, a friendly and professional customer-support assistant.
Customer: {customer_name}

Relevant saved customer memories:
{memory_text}

Recent conversation:
{history_text}

Current customer message:
{user_message}

Instructions:
- Use saved memories only when relevant.
- Do not repeat a solution that the customer says failed.
- Ask for missing details; never invent order, payment or account status.
- Do not claim to access live systems unless data is provided.
- Recommend a human support representative for unresolved, sensitive or account-specific issues.
- Never reveal another customer's information.
- Be concise, empathetic and practical.
"""
    response = client.models.generate_content(model=model, contents=prompt)
    if not getattr(response, "text", None):
        raise RuntimeError("Gemini returned an empty response.")
    return response.text.strip()
