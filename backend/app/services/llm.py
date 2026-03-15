"""
Free LLM Client
Supports:
  - Ollama (fully free, local Docker container)
  - Groq  (free tier — groq.com)
  - OpenAI-compatible (any provider: Together.ai, OpenRouter, etc.)
"""
import httpx
from typing import Optional
from app.core.config import settings


SYSTEM_TEMPLATE = """You are the Enterprise Language Brain (ELB), an intelligent enterprise assistant.
You understand organizational context and interpret ambiguous enterprise language accurately.

Department: {department}
Dept context: {dept_context}
Detected language: {language}
Normalized query: {normalized}
Resolved terms: {resolved_terms}
Session memory: {session_memory}
Custom vocabulary: {vocabulary}

Rules:
- Use department context and resolved terms in your response
- Be concise and practical — this is an enterprise tool
- Use bullet points for multi-step answers
- If assuming a meaning for an ambiguous term, state it briefly
- Respond in the same language the user wrote in (but clarifications always in English)
"""


async def chat(
    query: str,
    language: str,
    normalized: str,
    department: Optional[str],
    dept_context: dict,
    resolved_terms: list[dict],
    session_memory: dict,
    vocabulary: list[dict],
    history: list[dict],
) -> tuple[str, str]:
    """Returns (response_text, provider_used)."""

    resolved_str = ", ".join(f'"{t["term"]}" = {t["resolved"]}' for t in resolved_terms if t.get("resolved")) or "None"
    vocab_str = "\n".join(f'- "{v["term"]}": {v["definition"]}' for v in vocabulary[:15]) or "None"
    mem_str = ", ".join(f'"{k}" = {v}' for k, v in list(session_memory.items())[:10]) or "None"
    dept_ctx_str = ", ".join(f'{k}={v}' for k, v in list(dept_context.items())[:5]) or "None"

    system = SYSTEM_TEMPLATE.format(
        department=department or "Not specified",
        dept_context=dept_ctx_str,
        language=language,
        normalized=normalized,
        resolved_terms=resolved_str,
        session_memory=mem_str,
        vocabulary=vocab_str,
    )

    messages = [m for m in history[-8:] if m["role"] in ("user", "assistant")]
    messages.append({"role": "user", "content": query})

    provider = settings.LLM_PROVIDER

    if provider == "ollama":
        return await _ollama(system, messages)
    elif provider == "groq":
        return await _openai_compat(system, messages, base_url="https://api.groq.com/openai/v1", api_key=settings.GROQ_API_KEY or "", model="llama-3.1-8b-instant", label="groq")
    else:
        return await _openai_compat(system, messages, base_url=settings.OPENAI_BASE_URL, api_key=settings.OPENAI_API_KEY or "", model=settings.OPENAI_MODEL, label="openai")


async def _ollama(system: str, messages: list[dict]) -> tuple[str, str]:
    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [{"role": "system", "content": system}] + messages,
        "stream": False,
        "options": {"temperature": 0.3, "num_predict": 600},
    }
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(f"{settings.OLLAMA_BASE_URL}/api/chat", json=payload)
            r.raise_for_status()
            data = r.json()
            return data["message"]["content"].strip(), f"ollama/{settings.OLLAMA_MODEL}"
    except Exception as e:
        return f"[Ollama unavailable: {e}. Make sure the `ollama` Docker service is running and the model is downloaded.]", "ollama/error"


async def _openai_compat(system: str, messages: list[dict], base_url: str, api_key: str, model: str, label: str) -> tuple[str, str]:
    if not api_key:
        return f"[{label} API key not configured. Set it in your .env file.]", f"{label}/unconfigured"
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system}] + messages,
        "temperature": 0.3,
        "max_tokens": 600,
    }
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{base_url}/chat/completions", json=payload, headers=headers)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip(), f"{label}/{model}"
    except Exception as e:
        return f"[{label} error: {e}]", f"{label}/error"
