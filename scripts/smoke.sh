#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "smoke.sh is Stage 8. No model token before Stage 7 is green." >&2
exit 1
