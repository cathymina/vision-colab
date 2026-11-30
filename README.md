# Vision CoLab AI Learning Assistant

Vision CoLab is an independent portfolio project by Cathy Mi. It uses a computer vision case to help learners move from a hypothesis to a source-grounded explanation, a practice question and a written reflection. The public version includes five original synthetic notes.

[Watch the narrated English walkthrough](docs/media/demo.mp4) · [Tutor response and source](docs/media/03-evidence.webp) · [Quiz and feedback](docs/media/04-practice.webp) · [Test results](docs/TEST_RESULTS.md)

![Vision CoLab learning workspace](docs/media/01-workspace.webp)

## Start the lab

Use Python 3.10 or later. From the repository directory run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:8000. Windows PowerShell uses `.venv\Scripts\Activate.ps1`. On macOS, `bash Start_Mac.command` offers offline and Ollama modes. The launcher was syntax-checked on Linux. Offline mode retrieves and quotes passages. Its quiz feedback is a deterministic comparison.

## Run the local language model

The tested CPU configuration used llama.cpp b12864 and Qwen2.5-3B-Instruct Q4_K_M. With llama-server installed and the GGUF weights downloaded, start the model in one terminal and the app in another:

```bash
llama-server -m /path/to/model.gguf --host 127.0.0.1 --port 11435 --alias vision-qwen -c 8192 -np 1
```

```bash
COLAB_MODEL=vision-qwen COLAB_LLM_URL=http://127.0.0.1:11435/v1 python server.py --llm
```

The endpoint must support chat completions and JSON-schema output. With Ollama running locally, use `ollama pull qwen2.5:3b` followed by `COLAB_MODEL=qwen2.5:3b python server.py --llm`.

## Load a private course

Use the original lecture ZIP with the local importer. Keep the output outside the repository. Optional English OCR needs Tesseract English language data and a valid TESSDATA_PREFIX directory.

```bash
python prepare_course.py "/path/to/lectures.zip" --output ../private-index --ocr-empty
COLAB_MODEL=vision-qwen COLAB_LLM_URL=http://127.0.0.1:11435/v1 python server.py --data ../private-index --llm
```

An existing course-index.json.gz can be used directly by passing its containing folder to --data. The index contains private text. Verify formulas and diagrams in the original PDF using the physical page number. The app restricts private-document generation to a loopback endpoint.

## What happens in an activity

1. BM25 ranks page-bound passages with English tokens and Chinese character bigrams. A heuristic scope check can withhold a response.
2. The tutor, quiz or assessment prompt receives the selected evidence. Quiz references stay in server memory until feedback.
3. The service checks citation IDs and sends the candidate and evidence to a separate reviewer prompt on the same local model. A reviewer can accept an inaccurate explanation.
4. The student can expand each passage and export the activity history and reflection as JSON. No login is required. Tutor questions are independent.

## Test and adapt

Run `python -m unittest discover -s tests -v` and `node --check web/app.js`. The unit suite includes mocked model responses. Live browser and model results are in the verification record.

Edit case content in web/index.html and role instructions in prompts/. When adapting a case, test a correct explanation, a plausible misconception and an unrelated question. Faculty pilots, independent learning-outcome evaluation, screen-reader testing and Axiom/Hive integration remain open.
