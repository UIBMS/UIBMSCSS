#!/usr/bin/env bash
set -euo pipefail
recipe="$(bash "$(dirname "$0")/recipe-id.sh")"
image="ghcr.io/uibms/ci-wordpress"
tag="$image:recipe-$recipe"
# Use the immutable registry digest throughout an individual validation.
# The content-addressed recipe tag is only a discovery mechanism.
if ! manifest="$(docker buildx imagetools inspect "$tag")"; then
    echo "::error::Qualified CI image unavailable. Prepare recipe $recipe through the trusted environment workflow before validation; do not reinstall browser dependencies per job." >&2
    exit 1
fi
digest="$(printf '%s\n' "$manifest" | awk '/^Digest:[[:space:]]+sha256:[a-f0-9]+$/ {print $2}')"
if [[ ! "$digest" =~ ^sha256:[a-f0-9]{64}$ ]]; then
    echo "::error::Cannot resolve one immutable CI environment digest" >&2
    exit 1
fi
printf 'ci_recipe=%s\nci_image=%s@%s\n' "$recipe" "$image" "$digest" >> "$GITHUB_OUTPUT"
echo "CI-003 environment $image@$digest (recipe $recipe)"
