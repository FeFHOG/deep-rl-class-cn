#!/usr/bin/env python3
"""Structural QA for the Simplified Chinese tutorial translation."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path


CODE_FENCE_RE = re.compile(r"```[^\n]*\n[\s\S]*?```", re.MULTILINE)
INLINE_CODE_RE = re.compile(r"(?<!`)`[^`\n]+`(?!`)")
URL_RE = re.compile(r"https?://[^\s\"')>\]，。；：！？）】》]+")
ATTR_URL_RE = re.compile(r"\b(?:src|href)=\"(https?://[^\"]+)\"")
ANCHOR_RE = re.compile(r"\[\[[^\]]+\]\]")
TAG_RE = re.compile(r"</?([A-Za-z][A-Za-z0-9._-]*)\b[^>]*>")
MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
MATH_RE = re.compile(r"\$\$[\s\S]*?\$\$|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)")
HEADING_RE = re.compile(r"^(#{1,6})\s", re.MULTILINE)
LOCAL_RE = re.compile(r"^\s*-?\s*local:\s*(.+?)\s*$", re.MULTILINE)
MOJIBAKE_RE = re.compile(r"馃|鈥|猸愶笍|鐨|鍙|浼|绛|鏅|锛|銆|缁|璇|鎴|澶|鏈|鏍|妯|鏂|姝|瀹|杩|鍔")
CONTROL_MARKER_RE = re.compile(r"<<<(?:END_)?SEGMENT_\d+>>>|ZHPROTECT\d+TOKEN")


def cjk_ratio(text: str) -> float:
    cjk = len(re.findall(r"[\u3400-\u9fff]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return cjk / max(1, cjk + latin)


def url_counter(text: str) -> Counter[str]:
    attribute_urls = [re.sub(r"\s+", "", value) for value in ATTR_URL_RE.findall(text)]
    without_attributes = ATTR_URL_RE.sub("", text)
    return Counter(attribute_urls + URL_RE.findall(without_attributes))


def bold_marker_count(text: str) -> int:
    """Count Markdown emphasis delimiters, excluding code that may use ** as an operator."""
    without_code = CODE_FENCE_RE.sub("", text)
    without_code = INLINE_CODE_RE.sub("", without_code)
    return without_code.count("**")


def compare_sequence(
    label: str, source: str, translated: str, pattern: re.Pattern[str], errors: list[str], path: Path
) -> None:
    before = pattern.findall(source)
    after = pattern.findall(translated)
    if before != after:
        errors.append(f"{path}: {label} changed ({len(before)} -> {len(after)})")


def compare_multiset(
    label: str, source: str, translated: str, pattern: re.Pattern[str], errors: list[str], path: Path
) -> None:
    before = Counter(pattern.findall(source))
    after = Counter(pattern.findall(translated))
    if before != after:
        errors.append(f"{path}: {label} changed ({sum(before.values())} -> {sum(after.values())})")


def compare_required_multiset(
    label: str, source: str, translated: str, pattern: re.Pattern[str], errors: list[str], path: Path
) -> None:
    before = Counter(pattern.findall(source))
    after = Counter(pattern.findall(translated))
    missing = before - after
    if missing:
        errors.append(f"{path}: required {label} missing ({sum(missing.values())})")


def check_mdx(errors: list[str], warnings: list[str]) -> None:
    source_root = Path("units/en")
    translated_root = Path("units/zh")
    for source_path in sorted(source_root.rglob("*.mdx")):
        relative = source_path.relative_to(source_root)
        translated_path = translated_root / relative
        if not translated_path.exists():
            errors.append(f"missing MDX: {translated_path}")
            continue
        source = source_path.read_text(encoding="utf-8")
        translated = translated_path.read_text(encoding="utf-8")
        if source == translated:
            errors.append(f"untranslated exact copy: {translated_path}")
        ratio = cjk_ratio(translated)
        if ratio < 0.04:
            warnings.append(f"low CJK ratio {ratio:.3f}: {translated_path}")
        compare_sequence("code fences", source, translated, CODE_FENCE_RE, errors, translated_path)
        compare_required_multiset("inline code", source, translated, INLINE_CODE_RE, errors, translated_path)
        if url_counter(source) != url_counter(translated):
            errors.append(
                f"{translated_path}: URLs changed ({sum(url_counter(source).values())} -> {sum(url_counter(translated).values())})"
            )
        compare_multiset("Markdown link targets", source, translated, MARKDOWN_LINK_RE, errors, translated_path)
        compare_multiset("math", source, translated, MATH_RE, errors, translated_path)
        compare_sequence("heading levels", source, translated, HEADING_RE, errors, translated_path)
        compare_sequence("anchors", source, translated, ANCHOR_RE, errors, translated_path)
        compare_sequence("HTML/MDX tag sequence", source, translated, TAG_RE, errors, translated_path)
        if bold_marker_count(translated) % 2:
            errors.append(f"{translated_path}: unbalanced bold markers")
        if MOJIBAKE_RE.search(translated):
            errors.append(f"{translated_path}: contains mojibake")
        if CONTROL_MARKER_RE.search(translated):
            errors.append(f"{translated_path}: contains translation control marker")


def check_toctree(errors: list[str]) -> None:
    source_path = Path("units/en/_toctree.yml")
    translated_path = Path("units/zh/_toctree.yml")
    if not translated_path.exists():
        errors.append(f"missing TOC: {translated_path}")
        return
    source = source_path.read_text(encoding="utf-8")
    translated = translated_path.read_text(encoding="utf-8")
    if LOCAL_RE.findall(source) != LOCAL_RE.findall(translated):
        errors.append("units/zh/_toctree.yml: local paths changed")


def check_notebooks(errors: list[str], warnings: list[str]) -> None:
    sources = [p for p in sorted(Path("notebooks").rglob("*.ipynb")) if not p.stem.endswith("_zh")]
    for source_path in sources:
        translated_path = source_path.with_name(source_path.stem + "_zh.ipynb")
        if not translated_path.exists():
            errors.append(f"missing notebook: {translated_path}")
            continue
        source = json.loads(source_path.read_text(encoding="utf-8"))
        translated = json.loads(translated_path.read_text(encoding="utf-8"))
        before_cells = source.get("cells", [])
        after_cells = translated.get("cells", [])
        if len(before_cells) != len(after_cells):
            errors.append(f"{translated_path}: cell count changed")
            continue
        markdown_text: list[str] = []
        for index, (before, after) in enumerate(zip(before_cells, after_cells)):
            if before.get("cell_type") != after.get("cell_type"):
                errors.append(f"{translated_path}: cell {index} type changed")
                continue
            before_source = "".join(before.get("source", []))
            after_source = "".join(after.get("source", []))
            if before.get("cell_type") == "code" and before_source != after_source:
                errors.append(f"{translated_path}: code cell {index} changed")
            elif before.get("cell_type") == "markdown":
                markdown_text.append(after_source)
                compare_sequence(
                    f"markdown cell {index} code fences",
                    before_source,
                    after_source,
                    CODE_FENCE_RE,
                    errors,
                    translated_path,
                )
                if url_counter(before_source) != url_counter(after_source):
                    errors.append(f"{translated_path}: markdown cell {index} URLs changed")
                if Counter(INLINE_CODE_RE.findall(before_source)) - Counter(INLINE_CODE_RE.findall(after_source)):
                    errors.append(f"{translated_path}: markdown cell {index} required inline code missing")
                if Counter(MARKDOWN_LINK_RE.findall(before_source)) != Counter(MARKDOWN_LINK_RE.findall(after_source)):
                    errors.append(f"{translated_path}: markdown cell {index} Markdown links changed")
                if Counter(MATH_RE.findall(before_source)) != Counter(MATH_RE.findall(after_source)):
                    errors.append(f"{translated_path}: markdown cell {index} math changed")
                if HEADING_RE.findall(before_source) != HEADING_RE.findall(after_source):
                    errors.append(f"{translated_path}: markdown cell {index} heading levels changed")
                if bold_marker_count(before_source) != bold_marker_count(after_source):
                    errors.append(f"{translated_path}: markdown cell {index} bold markers changed")
                if MOJIBAKE_RE.search(after_source):
                    errors.append(f"{translated_path}: markdown cell {index} contains mojibake")
                if CONTROL_MARKER_RE.search(after_source):
                    errors.append(f"{translated_path}: markdown cell {index} contains translation control marker")
                prose_before = TAG_RE.sub("", URL_RE.sub("", CODE_FENCE_RE.sub("", before_source)))
                prose_after = TAG_RE.sub("", URL_RE.sub("", CODE_FENCE_RE.sub("", after_source)))
                latin_before = len(re.findall(r"[A-Za-z]", prose_before))
                if latin_before >= 80 and before_source == after_source:
                    warnings.append(f"possibly untranslated markdown cell {index}: {translated_path}")
                if latin_before >= 80:
                    ratio = len(after_source) / max(1, len(before_source))
                    if ratio < 0.25 or ratio > 2.2:
                        warnings.append(
                            f"suspicious markdown length ratio {ratio:.2f} at cell {index}: {translated_path}"
                        )
        ratio = cjk_ratio("\n".join(markdown_text))
        if ratio < 0.08:
            warnings.append(f"low notebook CJK ratio {ratio:.3f}: {translated_path}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    check_mdx(errors, warnings)
    check_toctree(errors)
    check_notebooks(errors, warnings)
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    print(f"QA summary: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
