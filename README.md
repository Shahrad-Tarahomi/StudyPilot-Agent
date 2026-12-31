# StudyPilot

StudyPilot is a Persian-first AI tutor for PDFs and PowerPoint slides. Ask questions across your notes, check answers against the original passages, or work through a lecture slide by slide. Reopen the chat to pick up where you left off.

> اسلایدهای ۱۰ تا ۱۵ رو با مثال توضیح بده.

The agent can read a specific page or use hybrid search (BM25 + multilingual E5) to find relevant passages. It checks quotes against the source text and saves lesson progress in SQLite.

## Quick start

Activate a Python 3.12 virtual environment and run this in the project folder.

```bash
python -m pip install -r requirements.txt
```

Copy [`.env.example`](.env.example) to `.env` and set `GROQ_API_KEY` using [Groq Console](https://console.groq.com/keys). For GapGPT, set `AI_PROVIDER=gapgpt`, `GAPGPT_API_KEY`, and `GAPGPT_MODEL` instead.

```bash
python -m streamlit run app.py
```

**Privacy** · StudyPilot stores files and chats locally. Your AI provider receives prompts and may receive chat history and document excerpts.
## Installation & Requirements

### Prerequisites

- [Python 3.12](https://www.python.org/downloads/) (recommended)
- [Git](https://git-scm.com/downloads) (optional)
- API Key from [Groq](https://console.groq.com/keys) or [GapGPT](https://gapgpt.app/)
- Internet connection

### Dependencies

| Package | Purpose |
|---------|---------|
| `openai` | LLM API integration |
| `httpx2` | HTTP client and timeout management |
| `streamlit` | Web interface |
| `sentence-transformers` | Text embeddings and semantic search |
| `numpy` | Vector operations |
| `python-dotenv` | Environment variable management |
| `python-pptx` | PowerPoint processing |
| `pypdf` | PDF processing |

### Installation

Clone the repository:

```bash
git clone https://github.com/Shahrad-Tarahomi/StudyPilot-Agent.git
cd StudyPilot-Agent
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

Install all dependencies:

```bash
python -m pip install -r requirements.txt
```

### Configuration

Copy `.env.example` to `.env` and configure your API key:

```env
AI_PROVIDER=groq
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

Never commit your `.env` file.

### Run

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

### Automatic Downloads

- **PyTorch** — installed as a dependency of Sentence Transformers.
- **[Multilingual E5 Small](https://huggingface.co/intfloat/multilingual-e5-small)** — downloaded automatically when document embeddings are first generated.

Initial startup and indexing may take some time.

### Development (Optional)

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```




[راهنمای فارسی](docs/FA.md) · [Changelog](CHANGELOG.md)
