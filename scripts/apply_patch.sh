#!/usr/bin/env bash
set -euo pipefail
file="${1:-/dev/stdin}"
git apply --index "$file"
echo "Patch appliqué. Committez avec : git commit -m \"apply patch\""
