#!/usr/bin/env bash
# Install the free coding agent (Cline CLI) and point it at Google's free-tier Gemini API.
#
# Costs nothing: Cline is open source (Apache-2.0), the model is Google AI Studio's free tier.
# No payment card is involved at any step.
#
# Usage:
#   GEMINI_API_KEY=... ./setup-free-agent.sh
#
# Free-tier reality check (read from AI Studio, Dec 24 2026):
#   gemini-3.x Flash   5 requests/min, 20 requests/day
#   gemini-3.1 Flash Lite  15 requests/min, 500 requests/day
#   gemini-2.5-flash   10+ requests/min, usable for small tasks
# One small agent task costs dozens of requests, so budget a few tasks per day.
set -euo pipefail

MODEL="${MODEL:-gemini-2.5-flash}"

if [ -z "${GEMINI_API_KEY:-}" ]; then
  echo "GEMINI_API_KEY is not set. Put the free AI Studio key in the environment first." >&2
  exit 2
fi

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js 20+ is required (Cline ships a platform binary but npm needs node)." >&2
  exit 3
fi

echo "Installing Cline CLI..."
npm install -g cline

echo "Configuring the free Gemini provider (model: ${MODEL})..."
cline auth --provider gemini --apikey "$GEMINI_API_KEY" --modelid "$MODEL"

cat <<'NOTE'

Done. Run it headless against a scratch clone, never a live checkout:

  CLINE_TRUST_WORKSPACE=1 cline --yolo -c /path/to/scratch-clone "your task"

Notes:
  * --yolo auto-approves shell commands in that directory. Use a disposable clone.
  * It leaves scratch files behind (repro.py etc). Clean up or work in a fresh clone.
  * On a 429 rate limit it aborts the run instead of waiting; the edits it already
    made stay on disk, uncommitted. Re-run when the minute resets.
NOTE
