# Release verification · November 30, 2026

| Check | Observed result |
| --- | --- |
| Python and JavaScript | 10 of 10 bundled tests passed. Node parsed web/app.js. Model doubles in the Python suite are separate from the live checks below. |
| Course import | 29 PDFs, 2,922 physical pages, 3,128 passages. Of the pages, 2,824 had native text, 85 yielded text via English OCR, and 13 remained without searchable text. |
| Live course RAG | The downsampling question retrieved the original filtering lecture, physical page 64. The generated explanation correctly connected the low-pass filter with reducing aliasing. An unrelated weather question was withheld. |
| Public model workflow | A real Chromium session sent tutor, quiz and feedback requests to the local service with Qwen2.5-3B-Instruct Q4_K_M via llama.cpp b12864. The tutor explained the inverse disparity relationship. The quiz asked for the depth formula and the feedback accepted the learner's correct answer. Each accepted activity passed the citation and reviewer stages. |
| Browser interactions | Checked the keyboard skip link, workspace focus, case reveal, topic selection, source expansion, quiz submission, feedback, JSON download and reset. At 390 CSS pixels the page had no horizontal overflow. |
| Accessibility | axe-core 4.10.3 reported zero violations across desktop start, expanded evidence, quiz feedback and mobile start. The color-contrast rule returned incomplete items. No screen-reader user evaluation or formal conformance audit was conducted. |
| Failure cases | Development runs exposed unstructured responses, missing citation IDs, and a reviewer accepting a reversed mathematical relationship. The release requests structured output and constrains citation IDs. Semantic review remains fallible. |

The sample is small. It demonstrates a working path and documents failures. It does not establish learning gains, grading accuracy or campus deployment readiness.
