"""Utilities for cleaning and parsing LLM JSON responses."""
import json
import re


def _strip_code_fences(text: str) -> str:
    # remove ```json ``` and similar fences
    return re.sub(r"```\w*\n|```", "", text)


def _remove_invalid_control_chars(text: str) -> str:
    # remove C0 control chars except for tab/newline/carriage return
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)


def parse_json_response(text: str):
    """Attempt to clean and parse a JSON response from the LLM.

    Returns parsed object or raises ValueError with a helpful message.
    """
    if text is None:
        raise ValueError("Empty response")

    s = text
    s = s.strip()
    s = _strip_code_fences(s)
    s = s.replace("\ufeff", "")
    s = _remove_invalid_control_chars(s)

    # Try direct parse
    try:
        return json.loads(s)
    except Exception:
        pass

    # Try to extract first JSON object/array using regex
    m = re.search(r"(\{.*\}|\[.*\])", s, re.DOTALL)
    if m:
        candidate = m.group(1)
        try:
            return json.loads(candidate)
        except Exception as e:
            raise ValueError(f"Failed to parse extracted JSON candidate: {e}; candidate snippet: {candidate[:500]}")

    raise ValueError("No JSON object found in LLM response")


def clean_text_response(text: str) -> str:
    """Clean LLM plain-text responses: remove code fences, BOM, and control characters."""
    if text is None:
        return ""
    s = text.strip()
    s = _strip_code_fences(s)
    s = s.replace("\ufeff", "")
    s = _remove_invalid_control_chars(s)
    return s
