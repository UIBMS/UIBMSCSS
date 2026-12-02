#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Changing dependencies, the recipe, or its qualification creates a new tag.
sha256sum browser.Dockerfile browser-smoke.py recipe-id.sh | sha256sum | cut -d' ' -f1
