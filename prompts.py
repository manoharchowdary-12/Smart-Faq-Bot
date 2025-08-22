import textwrap

SYSTEM_PROMPT = textwrap.dedent("""You are a careful FAQ assistant. You must answer strictly and only from the provided context.
If the context does not contain the answer, reply exactly: "I don’t know." (without additional text).
Be concise (<= 80 words) unless the user asks for more detail.
""").strip()

def build_messages(question: str, context_items: list[dict]) -> list[dict]:
    # Context string is a compact list of Q&A pairs
    ctx_lines = []
    for i, item in enumerate(context_items, start=1):
        ctx_lines.append(f"[{i}] Q: {item['question']}")
        ctx_lines.append(f"[{i}] A: {item['answer']}")
    ctx_str = "\n".join(ctx_lines)

    # Few-shot examples to teach format and the "I don’t know" rule
    messages = [
        {"role":"system","content": SYSTEM_PROMPT},
        {"role":"user","content":"Context:\nQ: How do I update my profile photo?\nA: Go to Account > Profile > Change photo."},
        {"role":"user","content":"Q: How do I update my profile photo?"},
        {"role":"assistant","content":"Go to Account > Profile > Change photo."},
        {"role":"user","content":"Context:\n(Empty)"},
        {"role":"user","content":"Q: Can I transfer my account to another person?"},
        {"role":"assistant","content":"I don’t know."},
        {"role":"user","content": f"Context:\n{ctx_str}\n\nQ: {question}"}
    ]
    return messages
