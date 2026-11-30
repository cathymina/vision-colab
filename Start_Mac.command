#!/bin/bash
# Launch locally. No remote LLM or private-data upload.
set -e
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null; then echo 'Install Python 3.10+ first: https://www.python.org/downloads/'; exit 1; fi
if [ ! -d .venv ]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
printf '\nChoose: 1 = offline demo; 2 = local Ollama LLM (requires Ollama installed).\n'
read -r -p 'Mode [1]: ' mode
args=()
if [ "$mode" = 2 ]; then
  if ! command -v ollama >/dev/null; then echo 'Install Ollama from https://ollama.com/download/mac and rerun.'; exit 1; fi
  if ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null; then open -a Ollama || true; for i in {1..25}; do curl -fsS http://127.0.0.1:11434/api/tags >/dev/null && break; sleep 1; done; fi
  curl -fsS http://127.0.0.1:11434/api/tags >/dev/null || { echo 'Start Ollama first.'; exit 1; }
  read -r -p 'Model [qwen2.5:3b]: ' model
  export COLAB_MODEL="${model:-qwen2.5:3b}"
  export COLAB_LLM_URL='http://127.0.0.1:11434/v1'
  unset COLAB_API_KEY
  ollama pull "$COLAB_MODEL"
  args+=(--llm)
fi
(sleep 2; open http://127.0.0.1:8000) &
python server.py "${args[@]}"
