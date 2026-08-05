#!/usr/bin/env python3
"""Translate the tutorial's prose with an OpenAI-compatible local model.

The script is deliberately conservative: code cells are never sent to the
model, and code fences, inline code, math, URLs, and HTML tags in Markdown are
replaced with immutable placeholders before translation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


SYSTEM_PROMPT = """你是一名专业的深度强化学习课程译者。把英文准确、自然地翻译成简体中文。
必须遵守：
1. 只翻译自然语言，不解释、不总结、不回答原文中的问题。
2. 所有形如 ZHPROTECT00000001TOKEN 的占位符必须逐字保留，不得增删、改写或调序。
3. 所有 <<<SEGMENT_0000>>> 和 <<<END_SEGMENT_0000>>> 标记必须逐字保留，数量和顺序不变。
4. 保留专业术语及固定缩写。术语首次出现可写为 English term（中文释义），之后以英文为主。
5. 固定保留：RL、DRL、MDP、MC、TD、Q-learning、DQN、Policy Gradient、REINFORCE、Actor-Critic、A2C、PPO、MARL、RLHF、LLM、Bellman equation、reward、return、state、action、policy、value、Q-value、advantage、Huggy、Unity、Godot、Doom、Optuna、CleanRL、Sample Factory。
6. 保持原有 Markdown 段落、标题级别、列表、表格和强调格式。
7. 教学语气清晰自然，使用“你”，不要使用生硬的逐字直译。
只输出翻译后的带标记文本。"""


PROTECTED_PATTERNS = [
    re.compile(r"```[\s\S]*?```"),
    re.compile(r"`[^`\n]+`"),
    # Formatting delimiters must survive verbatim; otherwise the model may
    # merge adjacent emphasis spans or leave an unmatched marker.
    re.compile(r"\*\*"),
    # Keep Markdown link syntax immovable while translating only its label.
    re.compile(r"\]\((?:https?://|/|\.\.?/|#)[^)\s]+\)"),
    re.compile(r"!?\["),
    re.compile(r"\]"),
    re.compile(r"\$\$[\s\S]*?\$\$"),
    re.compile(r"(?<!\\)\$(?!\s)[^$\n]+?(?<!\s)\$"),
    re.compile(r"\\\[[\s\S]*?\\\]"),
    re.compile(r"\\\([\s\S]*?\\\)"),
    re.compile(r"https?://[^\s)>\]]+"),
    re.compile(r"</?[A-Za-z][^>]*>"),
]
PROTECTED_UNION = re.compile("|".join(f"(?:{pattern.pattern})" for pattern in PROTECTED_PATTERNS))


def protect(text: str, namespace: int = 0) -> tuple[str, dict[str, str]]:
    protected: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        token = f"ZHPROTECT{namespace:04d}{len(protected):04d}TOKEN"
        protected[token] = match.group(0)
        return token

    for pattern in PROTECTED_PATTERNS:
        text = pattern.sub(replace, text)
    return text, protected


def restore(text: str, protected: dict[str, str]) -> str:
    missing = [token for token in protected if token not in text]
    if missing:
        raise ValueError(f"model dropped {len(missing)} protected token(s): {missing[:3]}")
    for token, original in protected.items():
        text = text.replace(token, original)
    leftovers = re.findall(r"ZHPROTECT\d{8}TOKEN", text)
    if leftovers:
        raise ValueError(f"unexpected protected token(s): {leftovers[:3]}")
    return text


def chat(endpoint: str, model: str, user_prompt: str, max_tokens: int = 2600) -> str:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
        "top_p": 0.8,
        "top_k": 20,
        "min_p": 0,
        "max_tokens": max_tokens,
        "reasoning_budget": 0,
        "chat_template_kwargs": {"enable_thinking": False},
        "stream": False,
        "cache_prompt": True,
    }
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                data = json.load(response)
            content = data["choices"][0]["message"]["content"]
            if not content.strip():
                raise ValueError("model returned an empty final answer")
            return content.strip()
        except (OSError, KeyError, ValueError, urllib.error.HTTPError) as exc:
            last_error = exc
            if attempt == 3:
                break
            time.sleep(2 ** attempt)
    raise RuntimeError(f"translation request failed after retries: {last_error}")


def translate_segments(
    segments: list[str], endpoint: str, model: str, max_chars: int
) -> list[str]:
    results: list[str] = [""] * len(segments)
    batch: list[tuple[int, str, dict[str, str]]] = []
    batch_chars = 0
    whitespace: dict[int, tuple[str, str]] = {}

    def process(items: list[tuple[int, str, dict[str, str]]]) -> None:
        blocks = []
        for index, masked, _ in items:
            blocks.append(
                f"<<<SEGMENT_{index:04d}>>>\n{masked}\n<<<END_SEGMENT_{index:04d}>>>"
            )
        last_error: Exception | None = None
        attempts = 3 if len(items) == 1 else 1
        for _ in range(attempts):
            try:
                output = chat(endpoint, model, "\n\n".join(blocks))
                parsed: dict[int, str] = {}
                for index, _, protected in items:
                    pattern = re.compile(
                        rf"<<<SEGMENT_{index:04d}>>>\s*([\s\S]*?)\s*<<<END_SEGMENT_{index:04d}>>>"
                    )
                    match = pattern.search(output)
                    if not match and len(items) == 1 and "<<<SEGMENT_" not in output:
                        raw_translation = output
                    elif not match:
                        raise ValueError(f"model output is missing segment {index:04d}")
                    else:
                        raw_translation = match.group(1)
                    if re.search(r"<<<(?:END_)?SEGMENT_\d+>>>", raw_translation):
                        raise ValueError(f"model duplicated a segment marker in {index:04d}")
                    prefix, suffix = whitespace.get(index, ("", ""))
                    parsed[index] = prefix + restore(raw_translation.strip(), protected) + suffix
                for index, text in parsed.items():
                    results[index] = text
                return
            except ValueError as exc:
                last_error = exc
        if len(items) > 1:
            midpoint = len(items) // 2
            process(items[:midpoint])
            process(items[midpoint:])
            return
        raise ValueError(f"segment validation failed after retries: {last_error}")

    def flush() -> None:
        nonlocal batch, batch_chars
        if not batch:
            return
        process(batch)
        batch = []
        batch_chars = 0

    for index, segment in enumerate(segments):
        if not segment.strip():
            results[index] = segment
            continue
        leading = re.match(r"^\s*", segment).group(0)
        trailing = re.search(r"\s*$", segment).group(0)
        end = len(segment) - len(trailing) if trailing else len(segment)
        core = segment[len(leading) : end]
        whitespace[index] = (leading, trailing)
        masked, protected = protect(core, index)
        residue = re.sub(r"ZHPROTECT\d{8}TOKEN", "", masked)
        if not re.search(r"[A-Za-z]", residue):
            results[index] = segment
            continue
        size = len(masked)
        if batch and batch_chars + size > max_chars:
            flush()
        batch.append((index, masked, protected))
        batch_chars += size
    flush()
    return results


def translate_notebook(
    source: Path, destination: Path, endpoint: str, model: str, max_chars: int
) -> None:
    data = json.loads(source.read_text(encoding="utf-8"))
    markdown_cells = [cell for cell in data.get("cells", []) if cell.get("cell_type") == "markdown"]
    templates: list[list[tuple[str, str | int]]] = []
    prose_segments: list[str] = []

    for cell in markdown_cells:
        original = "".join(cell.get("source", []))
        parts: list[tuple[str, str | int]] = []
        cursor = 0
        for match in PROTECTED_UNION.finditer(original):
            before = original[cursor : match.start()]
            if before:
                if re.search(r"[A-Za-z]", before):
                    parts.append(("translated", len(prose_segments)))
                    prose_segments.append(before)
                else:
                    parts.append(("literal", before))
            parts.append(("literal", match.group(0)))
            cursor = match.end()
        tail = original[cursor:]
        if tail:
            if re.search(r"[A-Za-z]", tail):
                parts.append(("translated", len(prose_segments)))
                prose_segments.append(tail)
            else:
                parts.append(("literal", tail))
        templates.append(parts)

    translated_prose = translate_segments(prose_segments, endpoint, model, max_chars)
    rebuilt_cells: list[str] = []
    for parts in templates:
        rebuilt_cells.append(
            "".join(
                translated_prose[value] if kind == "translated" else value
                for kind, value in parts
            )
        )

    for cell, text in zip(markdown_cells, rebuilt_cells):
        cell["source"] = text.splitlines(keepends=True)
        if text and not text.endswith("\n") and cell["source"]:
            cell["source"][-1] = cell["source"][-1].rstrip("\n")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


def notebook_dest(source: Path) -> Path:
    return source.with_name(source.stem + "_zh" + source.suffix)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="http://127.0.0.1:1338/v1")
    parser.add_argument("--model", default="Qwen3.5-9B-Q5_K_M")
    # A batch size of one prevents a small local model from mixing text across
    # Markdown cells. Structural correctness matters more than request count.
    parser.add_argument("--max-chars", type=int, default=1)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()

    paths = args.paths or sorted(Path("notebooks").rglob("*.ipynb"))
    paths = [p for p in paths if not p.stem.endswith("_zh")]
    if not paths:
        print("No source notebooks found.")
        return 0

    for number, source in enumerate(paths, start=1):
        destination = notebook_dest(source)
        if destination.exists() and not args.force:
            print(f"[{number}/{len(paths)}] skip {destination} (already exists)", flush=True)
            continue
        print(f"[{number}/{len(paths)}] translate {source} -> {destination}", flush=True)
        translate_notebook(source, destination, args.endpoint, args.model, args.max_chars)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        sys.exit(130)
