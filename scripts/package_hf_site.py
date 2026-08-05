#!/usr/bin/env python3
"""Package hf-doc-builder output as an upload-ready static website."""

from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path


COURSE_PATH = Path("deep-rl-course") / "main" / "zh"
PUBLIC_PATH = Path("docs") / COURSE_PATH


def safe_to_replace(path: Path) -> bool:
    resolved = path.resolve()
    anchor = Path(resolved.anchor)
    return resolved != anchor and len(resolved.parts) >= 3


def package(build_dir: Path, output_dir: Path, template_dir: Path) -> Path:
    source = build_dir / COURSE_PATH
    if not (source / "unit0" / "introduction.html").is_file():
        raise FileNotFoundError(f"hf-doc-builder output not found: {source}")
    if not template_dir.is_dir():
        raise FileNotFoundError(f"site-root templates not found: {template_dir}")
    if output_dir.exists():
        if not safe_to_replace(output_dir):
            raise ValueError(f"refusing to replace unsafe output path: {output_dir}")
        shutil.rmtree(output_dir)

    public_site = output_dir / PUBLIC_PATH
    public_site.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, public_site)

    for item in template_dir.iterdir():
        destination = output_dir / item.name
        if item.is_dir():
            shutil.copytree(item, destination)
        else:
            shutil.copy2(item, destination)

    # Static hosts resolve /path to /path/index.html. Keep the original .html
    # files too, so both Apache/Nginx and simple object storage work.
    html_files = list(public_site.rglob("*.html"))
    for html_file in html_files:
        if html_file.name == "index.html":
            continue
        route_dir = html_file.with_suffix("")
        route_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(html_file, route_dir / "index.html")

    archive = output_dir.with_suffix(".zip")
    if archive.exists():
        archive.unlink()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for file_path in sorted(output_dir.rglob("*")):
            if file_path.is_file():
                bundle.write(file_path, file_path.relative_to(output_dir))
    return archive


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--template-dir", type=Path, default=Path("deploy/site-root"))
    args = parser.parse_args()
    archive = package(args.build_dir, args.output_dir, args.template_dir)
    print(f"Upload directory: {args.output_dir.resolve()}")
    print(f"Upload archive:   {archive.resolve()}")


if __name__ == "__main__":
    main()
