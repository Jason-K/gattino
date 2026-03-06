import re


def extract_first_code_block(text: str) -> str:
    # Prefer fenced output when present, with or without a language tag.
    match = re.search(r"```(?:[a-zA-Z0-9_+-]+)?\s*\n?(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # Fallback for models that return raw command text (no fences).
    cleaned = text.strip().strip("`")
    if not cleaned:
        return ""

    for line in cleaned.splitlines():
        candidate = line.strip().strip("`")
        if candidate:
            return candidate
    return ""
