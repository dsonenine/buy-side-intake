#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "baseline.sh is Stage 9. No model token before Stage 7 is green." >&2
exit 1
