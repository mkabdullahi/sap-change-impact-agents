#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [[ -f .env ]]; then
  set -a
  source .env
  set +a
fi

export PYTHONPATH="$ROOT_DIR${PYTHONPATH:+:$PYTHONPATH}"
export LLM_BASE_URL="${LLM_BASE_URL:-https://generativelanguage.googleapis.com/v1beta/openai/}"
export LLM_MODEL="${LLM_MODEL:-openai/gemini-2.5-flash}"

if [[ -z "${LLM_API_KEY:-}" && -z "${OPENAI_API_KEY:-}" && -z "${GEMINI_API_KEY:-}" ]]; then
  echo "WARNING: No LLM_API_KEY / GEMINI_API_KEY / OPENAI_API_KEY set. Copy .env.example to .env and add your key."
fi

cleanup() {
  echo "Shutting down agents..."
  kill 0 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Syncing shared virtualenv..."
uv sync

echo "Starting Researcher (8001), Judge (8002), Builder (8003), Orchestrator (8004), App (8080)..."
uv run adk api_server --a2a --port 8001 agents/researcher &
uv run adk api_server --a2a --port 8002 agents/judge &
uv run adk api_server --a2a --port 8003 agents/builder &
uv run adk api_server --port 8004 agents/orchestrator &
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080 &

wait
