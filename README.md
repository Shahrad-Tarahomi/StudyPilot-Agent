# StudyPilot — Agentic RAG Study Assistant

StudyPilot is a Persian-first study assistant for your PDFs and PowerPoint slides. Ask a general question or look up a concept across several files. Open **Sources** to compare the answer with the text of a page or slide.

The Streamlit app stores files and the search index on your computer. Choose Groq or GapGPT for answer generation. The app sends your prompts and relevant material to the selected provider.

[راهنمای فارسی](docs/FA.md) · [Setup](#setup) · [Data and privacy](#data-and-privacy) · [Tests](#tests)

## Your first study session

After [setup](#setup), you can start chatting without uploading a file. Try this prompt in English or Persian.

> Explain the difference between `=` and `==` in C. Show me a short example in English.

### Study with your own files

The document list starts empty. No course materials are bundled with StudyPilot.

1. In **Upload Documents**, choose one PDF with selectable text or one PowerPoint file (`.pptx`). Click **Save Documents**.
2. Wait for **Indexed** under **My Documents**. The first run downloads the multilingual E5 embedding model. This may take a few minutes.
3. Pick a concept from your document. For example, if it covers C functions, ask the question below.

> طبق جزوه، متغیر محلی کجا تعریف می‌شود؟

For a specific location, include your filename and page or slide number. For example, replace the sample filename in this request with your own.

> Summarize page 2 of my PDF notes.pdf. Quote the supporting text.

Use the chat options menu to rename or delete conversations. Document-based answers appear after the app checks that the cited text occurs in the retrieved excerpts. A matching quotation alone does not establish that the model interpreted it correctly.

A page means its position in the PDF, counting the cover as page 1. Check important answers against the original, especially equations and code.

### Learn a complete lecture

Open **تدریس کامل جزوه**, select a PDF or PPTX and click **شروع تدریس**. StudyPilot processes up to six slides or pages per request and shows the lesson in order. You can also ask in Persian or Finglish. For example, try “همین جزوه رو از اول با مثال درس بده”.

The range includes both endpoints. Choose a start of 3 and an end of 5 to study three pages. Set the end to 0 for the rest of the document. Full lessons send the selected text to the provider and can use multiple requests.

The web app saves each completed batch in SQLite. Reopen the conversation under **Chat History** and click **ادامه از** to pick up where you left off. If no batch was saved, use **تلاش دوباره**. Keep the same source file available while resuming. Replacing a file with different material under the same name can invalidate saved positions. Check the original text under **Sources**. A matching line confirms where the text came from, but the explanation can still contain mistakes.

## Setup

Tested with Python 3.12. You need internet access and an API key for your chosen provider. Usage is subject to your account’s model access and limits. Open a terminal in the project folder containing `app.py`.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS or Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Copy the template only once. Set the variables for one provider in your local `.env` and restart the app.

| AI_PROVIDER | Key variable | Model variable |
| --- | --- | --- |
| `groq` (default) | `GROQ_API_KEY` from [Groq Console](https://console.groq.com/keys) | `GROQ_MODEL` defaults to `openai/gpt-oss-120b` |
| `gapgpt` | `GAPGPT_API_KEY` | Set `GAPGPT_MODEL` to an exact model ID available to your account |

Both configurations use the OpenAI Python client. Select a model supporting Chat Completions, tool calls, automatic tool selection and `max_completion_tokens`. Model availability and billing depend on the provider. The automated tests simulate requests and do not verify live model compatibility.

| Start | Windows PowerShell | macOS / Linux |
| --- | --- | --- |
| Web app | `.\.venv\Scripts\python.exe -m streamlit run app.py` | `.venv/bin/python -m streamlit run app.py` |
| Terminal chat | `.\.venv\Scripts\python.exe main.py` | `.venv/bin/python main.py` |

Open the local URL printed by Streamlit. Stop it with Ctrl+C. The terminal client reads files already in `documents/` and keeps chat history only for the current process. Type `exit` to leave.

## How a question reaches a document

```mermaid
flowchart TD
    A[Streamlit or CLI] --> B[Study agent]
    B --> C[Chat and tool selection]
    C --> D[Hybrid search and reranking]
    C --> E[Read slide or page]
    C --> F[Lesson range]
    D --> G[Generate answer and check quotes]
    E --> G
    F --> H[Explain batches and match source lines]
    H --> I[Web chat checkpoints in SQLite]
    G --> I
```

The agent can read an individual page or slide, list files, or search for a concept. The search tool combines multilingual E5 embeddings, BM25 text matches and matches on likely headings. Reciprocal rank fusion merges these rankings. A rule-based reranker rewards relevant headings. The optional cross-encoder is outside the default search path.

- **Indexing** splits each page or slide into overlapping chunks and stores text, metadata and embeddings in SQLite. Uploads update one document at a time. A version counter invalidates cached vectors and term counts after edits.
- **Chat** uses recent turns and a rolling summary of older messages. Long conversations can require extra provider requests.
- **Attribution** checks source IDs and matching excerpts. Retrieval can miss relevant material. Verify important claims in the original file.

To rebuild the index from files already in `documents/`, run `python build_index.py` from the project directory with the environment active.

| Component | Responsibility |
| --- | --- |
| `app.py` and `main.py` | Streamlit UI and terminal entry point |
| `agent/core.py` | Conversation state and tool calls |
| `agent/prompts.py` | Tutoring and source attribution instructions |
| `rag/` | Document processing, indexing, ranking and citation checks |
| `tools/` | File validation, document readers, tool schemas and registry |
| `database/memory.py` | Save, load, rename and delete web chats in SQLite |

## Retrieval experiment

Early exploratory results on five questions about C and algorithms, using a private slide collection. Hit@k measures whether a relevant passage appeared in the first k results. These scores describe retrieval only. They do not measure answer accuracy or predict performance on new material.

| Search method | Hit@1 | Hit@5 |
| --- | ---: | ---: |
| Persian semantic | 20% | 20% |
| English semantic | 80% | 80% |
| Multi-query | 80% | 80% |
| Hybrid | 80% | 100% |
| Hybrid with heading reranking | 100% | 100% |
| Cross-encoder trial | 40% | 80% |

The private dataset is excluded. A larger, shareable evaluation set is planned.

## Data and privacy

- Designed for **one person on a local machine**. The app binds to localhost by default. There are no user accounts or per-user data boundaries. Anyone with access to the running app can view the shared files and chat history.
- Uploads stay in `documents/`. The agent can send prompts, conversation history, filenames and extracted text to your provider. Use trusted documents that you have permission to share.
- Web conversations are stored in plain SQLite at `database/study.db`. Reopening a chat restores questions and final answers. Deleting a chat leaves uploaded documents in place. Removing a document leaves excerpts already saved in chat history. The search index in `database/vectors.db` also contains plaintext excerpts.
- Keep your key in `.env`. The repository excludes local credentials, uploads and database files. Always check staged changes before publishing.

## Scope and limits

- PDF and PPTX uploads up to 25 MiB per file. Uploading identical content under the same name reindexes the file. Rename a different file before uploading it under an existing name.
- Direct PDF lookup returns up to 4,000 characters per page. Indexing uses the available extracted text. Password-protected uploads are rejected.
- The slide reader extracts text frames. Scans, diagrams, tables and equation layouts may be missing or incomplete.
- Scanned pages require external OCR. The app expects selectable text.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Missing API key | Confirm that `.env` is next to `config.py` and restart the app. |
| Access denied or rate limit | Check model permissions and quotas in your provider dashboard. |
| No text found | Try a page with selectable text or run OCR separately. |
| File already exists | Choose a different filename before saving a second version. |

## Tests

From the project directory, run the following with the virtual environment active.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

The tests use temporary documents and a simulated model. They require no live API credentials. GitHub Actions runs the suite on pushes and pull requests.

## Roadmap

- Test grounding and retrieval on a larger bilingual benchmark.
- Add OCR for scanned pages and image-only slides.
- Separate the API layer from the Streamlit interface.

See the [changelog](CHANGELOG.md) for release notes.

Built by [Shahrad Tarahomi](https://github.com/Shahrad-Tarahomi).
