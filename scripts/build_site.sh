#!/usr/bin/env bash
set -euo pipefail

BUILD_DIR="${1:-build/hf-docs}"
OUTPUT_DIR="${2:-build/site-upload}"
KIT_DIR="${DOC_BUILDER_KIT_DIR:-.doc-builder/kit}"

python scripts/prepare_standalone_kit.py --kit-dir "$KIT_DIR"

doc-builder build deep-rl-course units/zh \
  --build_dir "$BUILD_DIR" \
  --clean \
  --html \
  --not_python_module \
  --language zh \
  --version main \
  --repo_owner FeFHOG \
  --repo_name deep-rl-class-cn \
  --version_tag_suffix=

python scripts/package_hf_site.py \
  --build-dir "$BUILD_DIR" \
  --output-dir "$OUTPUT_DIR"
