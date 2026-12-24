# StudyPilot-Agent

Ask about a specific slide or PDF page and get a step-by-step explanation in Persian or English. StudyPilot pairs a local Streamlit app with a Groq-hosted language model. It can also answer Persian questions typed in Latin letters (Finglish).

[راهنمای فارسی](docs/FA.md) · [Setup](#setup) · [Data and privacy](#data-and-privacy) · [Tests](#tests)

## Your first study session

After [setup](#setup), you can start chatting without uploading a file. Try this prompt in English or Persian.

> Explain the difference between `=` and `==` in C. Show me a short example, then give me one practice question.

### Study with your own files

The document list starts empty. No course materials are bundled with StudyPilot.

1. In **Upload Documents**, choose one PDF with selectable text or one PowerPoint file (`.pptx`). Click **Save Documents**.
2. Check that the filename appears under **My Documents**. If the first page or slide is a cover, pick a number with lesson content instead.
3. Try the matching prompt below. If you have several files, include the exact filename shown in the sidebar.

**PDF**

> Summarize page 1 of my PDF in three bullet points. Include the filename and page number.

**PowerPoint**

> Explain slide 1 of my presentation in plain language. Give me one example of your own and label it separately.

Use the pencil icon to name the conversation. You can return to it later from **Chat History**.

A page means its position in the PDF, counting the cover as page 1. Check important answers against the original, especially equations and code.

## Setup

Tested with Python 3.12. You need internet access and [your own Groq API key](https://console.groq.com/keys). Usage is subject to your account’s model access and limits. Open a terminal in the project folder containing `app.py`.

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

Copy the template only on first setup. Edit the local `.env` and put your key after `GROQ_API_KEY=`. The default model is `openai/gpt-oss-120b`. To switch models, set `GROQ_MODEL` to a Groq model that supports function calling. Restart the app after editing the file.

| Start | Windows PowerShell | macOS / Linux |
| --- | --- | --- |
| Web app | `.\.venv\Scripts\python.exe -m streamlit run app.py` | `.venv/bin/python -m streamlit run app.py` |
| Terminal chat | `.\.venv\Scripts\python.exe main.py` | `.venv/bin/python main.py` |

Open the local URL printed by Streamlit. Stop it with Ctrl+C. The terminal client reads files already in `documents/` and keeps chat history only for the current process. Type `exit` to leave.

## How a question reaches a document

For a question about a slide, the model can request `list_documents` to identify a filename, then `read_powerpoint` to extract that slide. The Python agent executes registered tools and sends their results back to the model. The same loop handles PDF pages via `read_pdf`. Each turn allows up to five model requests.

| Component | Responsibility |
| --- | --- |
| `app.py` and `main.py` | Streamlit UI and terminal entry point |
| `agent/core.py` | Conversation state and tool calls |
| `agent/prompts.py` | Tutoring and source attribution instructions |
| `tools/` | File validation, document readers, tool schemas and registry |
| `database/memory.py` | Save, load, rename and delete web chats in SQLite |

## Data and privacy

- Designed for **one person on a local machine**. The app binds to localhost by default. There are no user accounts or per-user data boundaries. Anyone with access to the running app can view the shared files and chat history.
- Uploads stay in `documents/`. The agent can send prompts, conversation history, filenames and extracted text to Groq. Use trusted documents that you have permission to share.
- Web conversations are stored in plain SQLite at `database/study.db`. Reopening a chat restores questions and final answers. Deleting a chat leaves uploaded documents in place.
- Keep your key in `.env`. The repository excludes local credentials, uploads and database files. Always check staged changes before publishing.

## Scope and limits

- PDF and PPTX uploads up to 25 MiB per file. Duplicate filenames are rejected.
- The PDF reader returns up to 4,000 characters per page and flags truncated text. Password-protected uploads are rejected.
- The slide reader extracts text frames. Scans, diagrams, tables and equation layouts may be missing or incomplete.
- Page and slide lookup are available today. Semantic search across lectures and OCR are planned.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Missing API key | Confirm that `.env` is next to `config.py` and restart the app. |
| Access denied or rate limit | Check model permissions and quotas in the Groq console. |
| No text found | Try a page with selectable text or run OCR separately. |
| File already exists | Choose a different filename before saving a second version. |

## Tests

From the project directory, run the following with the virtual environment active.

```bash
python -m unittest discover -s tests -v
```

The tests use temporary documents and a simulated model. They require no live Groq credentials. GitHub Actions runs the suite on pushes and pull requests.

Built by [Shahrad Tarahomi](https://github.com/Shahrad-Tarahomi).
