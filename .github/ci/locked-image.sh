#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
recipe="$(bash recipe-id.sh)"
locked_recipe="$(jq -er 'select(.version==1) | .recipe' browser-image.lock.json)"
image="$(jq -er '.image' browser-image.lock.json)"
if [[ "$recipe" != "$locked_recipe" || ! "$recipe" =~ ^[a-f0-9]{64}$ ||
      ! "$image" =~ ^ghcr\.io/uibms/ci-wordpress@sha256:[a-f0-9]{64}$ ]]; then
    echo "::error::Dependency recipe has no matching immutable qualified image lock. Run the trusted environment preparation workflow and review its actual digest before changing the lock; no per-job dependency installation fallback." >&2
    exit 1
fi
printf 'ci_recipe=%s\nci_image=%s\n' "$recipe" "$image" >> "$GITHUB_OUTPUT"
echo "CI-003 locked environment $image (recipe $recipe)"
