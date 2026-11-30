# Vision CoLab — Evidence-grounded AI learning lab

An independent portfolio prototype for human–AI collaborative learning, using computer vision as a case study. Designed to illustrate the technical and pedagogical requirements of the Human-AI CoLab Design GRA posting. **Not an official University of Waterloo tool.**

## What you can demonstrate

- A responsive HTML/CSS/JavaScript interface, Python HTTP API, and accessible native form controls.
- Retrieval-augmented generation: page-aware PDF extraction, overlapping chunks, bilingual lexical tokenization, BM25 retrieval, source IDs, source excerpts and physical PDF page numbers. This is lexical RAG, not a vector/embedding database.
- Separate Tutor, Quiz, Assessment, and Reviewer prompts, plus bounded sequential orchestration. In LLM mode, the task agent generates JSON; the application checks citation IDs; the reviewer decides whether the response is supported. These are role-based LLM calls, not four separately trained models or an autonomous multi-agent framework.
- Course-scope routing, simple injection detection, output checks and abstention; a reviewer can still make mistakes. None is a comprehensive security boundary.
- Scenario-based learning: a stereo-vision case reveals observations after the learner forms a hypothesis. The quiz workflow keeps the reference answer on the server until feedback; source excerpts remain available for open-book practice.
- Session reflection and JSON portfolio export; no login, database or persistent conversation history.

## Quick start (macOS, Windows or Linux)

Python 3.10+ recommended. In Terminal, open the extracted `vision-colab` folder:

```bash
cd vision-colab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

On Windows PowerShell, use `py -m venv .venv` and `.venv\Scripts\Activate.ps1` instead. Open **http://127.0.0.1:8000** in a browser. Ctrl+C stops the server. If port 8000 is occupied, use `python server.py --port 8001`.

The default mode is a real, offline extractive baseline. It runs retrieval, displays relevant text and citations, supports a templated self-check and quiz, and **does not pretend to be an LLM**. With no PDFs, it uses the original synthetic notes shipped in `data/demo.md`. The bilingual language selector applies to LLM mode; demo excerpts retain source language.

### Add your course materials privately

Copy the two separately provided PDFs into `data/`, or copy your authorized lecture PDF files there. For the original course export ZIP, extract it locally and copy the relevant PDFs (not ZIPs) into `data/`. The server indexes the PDFs on every startup; restart after adding or replacing documents. No external embedding service or vector database is needed.

The two recovered sources were `SYDE671_Course_Outline_EN_ZH.pdf` (8 physical pages) and `SYDE671_Final_Exam_Study_Guide_EN_ZH.pdf` (56 pages). These are derived study materials, not the instructor's original lecture slides. Their citations in prose do not certify original slide content. The original archive was found but not available for raw-byte access during prototype preparation. The app was tested with the recovered PDFs (125 chunks), not the complete slide archive. Extraction is text-only; scan pages, mathematical typesetting and diagrams may be incomplete. Import original lecture PDFs and check sample source pages before relying on it for course learning.

Do not upload private course content to GitHub. The public repository ignores all `data/` files except the demo and README. The source pack is separate and is for authorized local use. Avoid committing extracted indexes or exported study sessions with confidential material. Check `git status` before pushing.

### Enable real LLM agents

The default endpoint is a local OpenAI-compatible Ollama server. This is optional: install Ollama from its official website and choose an available model suitable for your Mac's memory. Example (the model name is configurable):

```bash
# Terminal 1: if Ollama is not already running
ollama serve
```

```bash
# Terminal 2: with the Python virtual environment activated
ollama pull qwen2.5:7b
export COLAB_MODEL='qwen2.5:7b'
export COLAB_LLM_URL='http://127.0.0.1:11434/v1'
python server.py --llm
```

If your computer cannot run a 7B model, choose a smaller compatible model and set `COLAB_MODEL` accordingly. Model availability, installation and JSON compliance must be checked locally. The implementation expects the `/chat/completions` JSON interface. `COLAB_LLM_URL`, `COLAB_MODEL`, and `COLAB_API_KEY` can also configure an authorized remote OpenAI-compatible provider. Never put an API key in source code; set it in your shell. Remote requests send the student's input and selected course excerpts to that provider; obtain instructor/institutional permission and use approved services before enabling a remote provider. Local Ollama is the privacy-preserving default. This project does not include any API credential.

**Verification status:** real course retrieval, offline workflow and HTTP endpoints were tested. The LLM integration was tested using deterministic mocked responses for success, invalid citations, reviewer rejection and unavailable provider. No live model endpoint or API key was available in the build environment. Before an interview, run a real local model and complete the live acceptance checks in `docs/DEMO.md`. Until then, describe the LLM integration as implemented but not live-validated.

## Architecture

```mermaid
flowchart TD
  A[Private PDFs or synthetic demo] --> B[Page extraction and chunking]
  B --> C[BM25 index]
  U[Browser: question or quiz] --> G[Input guard and scope gate]
  C --> G
  G -->|Relevant evidence| R[Task router]
  G -->|No evidence| X[Abstain]
  R --> T[Tutor Agent]
  R --> Q[Quiz Agent]
  R --> F[Assessment Agent]
  T --> V[Citation ID validation]
  Q --> V
  F --> V
  V --> J[Reviewer Agent]
  J -->|Pass| O[Response and source excerpts]
  J -->|Reject| X
  O --> H[Reflection and session export]
```

In offline mode the task and reviewer LLM calls are replaced by a clearly labeled deterministic baseline. In LLM mode the selected task agent and reviewer are called in sequence; the UI shows actual workflow steps. The app does not fabricate agent traces.

## Repository layout

```
vision-colab/
  server.py        # Local HTTP server and API
  colab.py         # Index, retrieval, LLM adapter, orchestration
  prompts/         # Task-specific and reviewer instructions
  web/             # HTML, CSS, JavaScript
  data/            # Synthetic demo + ignored private PDFs
  tests/           # Standard-library unit and HTTP tests
  docs/            # Design decisions, test results, interview guide
  requirements.txt
  README.md
```

## Automated tests

```bash
python -m unittest discover -s tests -v
python -m compileall -q colab.py server.py tests
```

Optional JavaScript syntax check: `node --check web/app.js` (Node is not required to run the web app). The automated tests cover topic retrieval, out-of-scope refusal, prompt override refusal, quiz/feedback, mocked task/reviewer workflow, invalid citations, reviewer rejection, provider failure, missing quiz, and local HTTP behavior. Tests do not prove factual correctness of every response, comprehensive accessibility or production security.

## Publish the code on GitHub

Create an empty repository named `vision-colab` in your own GitHub account (private until you verify all files). Do not create an initial README if pushing these files as the first commit. In your terminal:

```bash
git init
git add .
git status --short  # verify no course PDFs, API keys, or personal data appear
git commit -m "Add evidence-grounded learning lab prototype"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/vision-colab.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. GitHub Pages alone cannot run this Python backend. Share the code repository and a short recorded local demo, or discuss an approved authenticated deployment with the institution. Do not bind this prototype to a public address: it has no authentication, institutional review, rate limiting or multi-user isolation.

## Credits and scope

Built as an application-preparation prototype with AI-assisted development. Review the implementation, run the tests and live acceptance checks yourself, and be able to explain the architecture before representing it as your own project. The synthetic demonstration notes are original educational examples. The course PDFs are excluded from public source distribution. No claim of affiliation, formal assessment, WCAG/AODA compliance or production readiness is made.

## Mac launcher and continuation status

Run `bash Start_Mac.command` from the project folder. Choose 1 for the offline workflow or 2 for a local Ollama model (defaults to a smaller 3B model). Download size and model performance vary; verify JSON output and answers yourself. See `docs/WORK_HANDOFF.md` for the latest verification and blockers. To create the private repository, visit https://github.com/new and use the name `vision-colab`; keep course documents out of Git. The authenticated account observed during handoff was `cathymina`.
