"""
ACM input/output formatter with optional AI-based normalization.
"""
import html
import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

import requests

try:
    from config import ACM_AI_ENDPOINT, ACM_AI_API_KEY, ACM_AI_MODEL
except Exception:
    ACM_AI_ENDPOINT = ""
    ACM_AI_API_KEY = ""
    ACM_AI_MODEL = "gpt-4o-mini"

AI_TIMEOUT_SECONDS = 20


def format_problem_acm(
    detail_data: Dict[str, Any],
    content_html: str,
    example_testcases: List[Dict[str, str]]
) -> Dict[str, Any]:
    """Format problem content/examples into ACM stdin/stdout style."""
    ai_result = _try_ai_format(detail_data, content_html, example_testcases)
    if ai_result:
        return ai_result

    input_spec, output_spec = _build_acm_io_spec(detail_data.get("metaData"))
    formatted_content = _prepend_acm_block(content_html, input_spec, output_spec)
    normalized_examples = _normalize_examples(example_testcases)

    return {
        "content": formatted_content,
        "example_testcases": normalized_examples,
    }


def _build_acm_io_spec(meta_data_raw: Optional[str]) -> Tuple[str, str]:
    if not meta_data_raw:
        return "", ""

    try:
        meta = json.loads(meta_data_raw)
    except Exception:
        return "", ""

    params = meta.get("params", []) or []
    input_lines = []
    for param in params:
        name = str(param.get("name", "")).strip()
        param_type = str(param.get("type", "")).strip()
        if name and param_type:
            input_lines.append(f"{name}: {param_type}")
        elif name:
            input_lines.append(name)
        elif param_type:
            input_lines.append(param_type)

    return_type = meta.get("return", {}).get("type", "") if isinstance(meta.get("return"), dict) else ""

    return "\n".join(input_lines).strip(), str(return_type).strip()


def _prepend_acm_block(content_html: str, input_spec: str, output_spec: str) -> str:
    if "acm-io-block" in content_html:
        return content_html

    input_text = input_spec or "(see description)"
    output_text = output_spec or "(see description)"
    block_text = f"Input:\n{input_text}\n\nOutput:\n{output_text}"
    block_html = (
        "<div class=\"acm-io-block\">"
        "<h3>ACM Input/Output</h3>"
        f"<pre>{html.escape(block_text)}</pre>"
        "</div>"
    )

    return f"{block_html}\n{content_html}" if content_html else block_html


def _normalize_examples(example_testcases: List[Dict[str, str]]) -> List[Dict[str, str]]:
    normalized = []
    for item in example_testcases or []:
        if isinstance(item, dict):
            raw_input = str(item.get("input", "")).strip()
            raw_output = str(item.get("expected_output", "")).strip()
        else:
            raw_input = str(item).strip()
            raw_output = ""

        normalized.append({
            "input": _normalize_example_input(raw_input),
            "expected_output": _normalize_example_output(raw_output),
        })

    return normalized


def _normalize_example_input(raw_input: str) -> str:
    text = _clean_html_text(_strip_io_prefix(raw_input))
    if not text:
        return text

    if "=" not in text:
        normalized_stream = _normalize_numeric_stream(text)
        return normalized_stream or text

    parts = _split_top_level_commas(text)
    values = []
    array_values = None
    scalar_values = []

    for part in parts:
        if "=" in part:
            _, value = part.split("=", 1)
            value = value.strip()
        else:
            value = part.strip()

        if _is_bracket_list(value):
            array_values = _parse_bracket_list(value)
            values.append(" ".join(array_values))
        else:
            values.append(value)
            scalar_values.append(value)

    if array_values is not None and scalar_values:
        n_value = str(len(array_values))
        target_value = scalar_values[-1]
        return "\n".join([n_value, " ".join(array_values), target_value]).strip()

    return "\n".join(v for v in values if v)


def _normalize_example_output(raw_output: str) -> str:
    return _clean_html_text(_strip_io_prefix(raw_output))


def _strip_io_prefix(text: str) -> str:
    if not text:
        return text

    patterns = [
        r"^Input\s*[:\u003a]\s*",
        r"^\u8f93\u5165\s*[:\u003a]\s*",
        r"^Output\s*[:\u003a]\s*",
        r"^\u8f93\u51fa\s*[:\u003a]\s*",
    ]

    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    return text.strip()


def _clean_html_text(text: str) -> str:
    if not text:
        return text
    text = html.unescape(text)
    text = text.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", text).strip()


def _normalize_numeric_stream(text: str) -> Optional[str]:
    tokens = re.findall(r"-?\d+", text)
    if not tokens:
        return None

    try:
        n_value = int(tokens[0])
    except ValueError:
        return None

    if n_value >= 0 and len(tokens) == n_value + 2:
        array_part = " ".join(tokens[1:1 + n_value])
        target_part = tokens[-1]
        return f"{n_value}\n{array_part}\n{target_part}"

    return " ".join(tokens)


def _is_bracket_list(text: str) -> bool:
    return text.strip().startswith("[") and text.strip().endswith("]")


def _parse_bracket_list(text: str) -> List[str]:
    match = re.search(r"\[(.*?)\]", text)
    if not match:
        return []
    inner = match.group(1)
    if not inner.strip():
        return []
    parts = [p.strip() for p in inner.split(",")]
    values = []
    for part in parts:
        if not part:
            continue
        sub_parts = part.split()
        values.extend([p for p in sub_parts if p])
    return values


def _split_top_level_commas(text: str) -> List[str]:
    parts = []
    buffer = []
    depth = 0
    quote_char = None
    escape = False

    for char in text:
        if quote_char:
            buffer.append(char)
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == quote_char:
                quote_char = None
            continue

        if char in ("\"", "'"):
            quote_char = char
            buffer.append(char)
            continue

        if char in "[{(":
            depth += 1
            buffer.append(char)
            continue
        if char in "]})":
            depth = max(depth - 1, 0)
            buffer.append(char)
            continue

        if char == "," and depth == 0:
            parts.append("".join(buffer).strip())
            buffer = []
            continue

        buffer.append(char)

    if buffer:
        parts.append("".join(buffer).strip())

    return [p for p in parts if p]


def _try_ai_format(
    detail_data: Dict[str, Any],
    content_html: str,
    example_testcases: List[Dict[str, str]]
) -> Optional[Dict[str, Any]]:
    endpoint = ACM_AI_ENDPOINT or os.getenv("ACM_AI_ENDPOINT")
    if not endpoint:
        return None

    api_key = ACM_AI_API_KEY or os.getenv("ACM_AI_API_KEY", "")
    model = ACM_AI_MODEL or os.getenv("ACM_AI_MODEL", "gpt-4o-mini")

    prompt = (
        "You are given a LeetCode problem description (HTML), metadata, and example testcases. "
        "Answer in Chinese. "
        "Infer an ACM stdin/stdout format for THIS problem (do not copy any fixed template). "
        "Rewrite the content_html to include explicit Input/Output sections and adjust example blocks to match ACM input. "
        "In content_html, rewrite EACH example block so its Input/Output lines exactly match the normalized ACM stdin/stdout. "
        "Normalize example_testcases so each input is exactly what should be fed to stdin, and expected_output is the exact stdout. "
        "Return ONLY a JSON object with keys: content_html, example_testcases (list of {input, expected_output})."
    )

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You format problems for ACM stdin/stdout."},
            {"role": "user", "content": prompt},
            {
                "role": "user",
                "content": json.dumps({
                    "metaData": detail_data.get("metaData"),
                    "content_html": content_html,
                    "example_testcases": example_testcases,
                })
            }
        ],
        "temperature": 0.1,
    }

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        response = requests.post(endpoint, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        content = _extract_ai_content(data)
        if not content:
            return None

        parsed = _extract_json_object(content)
        if not parsed:
            return None

        if "content_html" not in parsed or "example_testcases" not in parsed:
            return None

        return {
            "content": parsed.get("content_html", content_html),
            "example_testcases": parsed.get("example_testcases", example_testcases),
        }
    except Exception:
        return None


def _extract_ai_content(response_json: Dict[str, Any]) -> Optional[str]:
    choices = response_json.get("choices", [])
    if not choices:
        return None
    message = choices[0].get("message", {})
    return message.get("content") if isinstance(message, dict) else None


def _extract_json_object(text: str) -> Optional[Dict[str, Any]]:
    if not text:
        return None

    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return None

    try:
        return json.loads(match.group(0))
    except Exception:
        return None

