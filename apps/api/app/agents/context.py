"""Shared helpers for agents: prompt context + domain inference."""

from __future__ import annotations

import re


def derive_context(prompt: str, kind: str) -> dict:
    """Heuristically extract a name + domain entities from the prompt.

    Used to lightly tailor mock-mode output (and to name new projects) so the
    generated artifacts feel specific to the request.
    """
    cleaned = re.sub(r"[^a-zA-Z0-9 ]", " ", prompt).strip()
    words = [w for w in cleaned.split() if len(w) > 2]
    stop = {
        "build", "make", "create", "want", "need", "application", "app",
        "platform", "system", "the", "for", "and", "with", "that", "this",
        "me", "a", "an", "to",
    }
    keywords = [w for w in words if w.lower() not in stop][:4]
    title = " ".join(w.capitalize() for w in keywords) or "Acme Product"
    slug = re.sub(r"\s+", "-", title.lower()) or "acme-product"

    entity_map = {
        "food": ["Restaurant", "MenuItem", "Order", "Delivery"],
        "delivery": ["Courier", "Order", "Address", "Delivery"],
        "commerce": ["Product", "Cart", "Order", "Payment"],
        "shop": ["Product", "Cart", "Order", "Payment"],
        "social": ["Post", "Comment", "Follow", "Reaction"],
        "learning": ["Course", "Lesson", "Enrollment", "Quiz"],
        "crm": ["Contact", "Deal", "Pipeline", "Activity"],
        "chat": ["Conversation", "Message", "Channel", "Member"],
    }
    entities: list[str] = []
    low = prompt.lower()
    for key, ents in entity_map.items():
        if key in low:
            entities = ents
            break
    if not entities:
        entities = ["Item", "Category", "Order", "Review"]

    return {"title": title, "slug": slug, "entities": entities, "kind": kind}


def build_user_context(state: dict) -> str:
    """Assemble the user-message context handed to an agent in live LLM mode."""
    parts = [
        f"Product idea: {state.get('prompt', '')}",
        f"Kind: {state.get('kind', 'saas')}",
    ]
    if state.get("memory_context"):
        parts.append(f"User memory/preferences:\n{state['memory_context']}")
    if state.get("prd"):
        parts.append(f"PRD: {state['prd']}")
    if state.get("architecture"):
        parts.append(f"Architecture: {state['architecture']}")
    if state.get("design_system"):
        parts.append(f"Design system: {state['design_system']}")
    return "\n\n".join(parts)


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {i}" for i in items)


def snake(name: str) -> str:
    return name.lower()
