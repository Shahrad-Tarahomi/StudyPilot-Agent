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

[راهنمای فارسی](docs/FA.md) · [Changelog](CHANGELOG.md)
