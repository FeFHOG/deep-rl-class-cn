#!/usr/bin/env python3
"""Overlay the standalone navigation shell onto Hugging Face doc-builder's kit."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import yaml


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit-dir", type=Path, required=True)
    parser.add_argument(
        "--overlay-dir", type=Path, default=Path("deploy/standalone-kit")
    )
    parser.add_argument("--toc-file", type=Path, default=Path("units/zh/_toctree.yml"))
    args = parser.parse_args()

    routes = args.kit_dir / "src" / "routes"
    if not (routes / "+layout.svelte").is_file():
        raise FileNotFoundError(f"doc-builder kit routes not found: {routes}")
    if not args.overlay_dir.is_dir():
        raise FileNotFoundError(f"standalone overlay not found: {args.overlay_dir}")
    if not args.toc_file.is_file():
        raise FileNotFoundError(f"course table of contents not found: {args.toc_file}")

    for source in args.overlay_dir.iterdir():
        if source.is_file():
            shutil.copy2(source, routes / source.name)

    postbuild = args.kit_dir / "postbuild.sh"
    standalone_css_command = "node src/routes/build-standalone-css.mjs"
    postbuild_text = postbuild.read_text(encoding="utf-8")
    if standalone_css_command not in postbuild_text:
        postbuild.write_text(
            postbuild_text.rstrip() + "\n\n" + standalone_css_command + "\n",
            encoding="utf-8",
            newline="\n",
        )

    chapters = yaml.safe_load(args.toc_file.read_text(encoding="utf-8"))
    flat_chapters: list[dict[str, str]] = []

    def flatten(chapter: dict) -> None:
        entry = {"title": str(chapter["title"])}
        if chapter.get("local"):
            entry["local"] = str(chapter["local"])
        flat_chapters.append(entry)
        for section in chapter.get("sections") or []:
            flatten(section)

    for chapter in chapters:
        flatten(chapter)

    toc_module = "const toc = " + json.dumps(
        flat_chapters, ensure_ascii=False, indent=2
    ) + " as const;\n\nexport default toc;\n"
    (routes / "standalone-toc.ts").write_text(toc_module, encoding="utf-8")
    print(f"Standalone shell installed in: {routes.resolve()}")


if __name__ == "__main__":
    main()
