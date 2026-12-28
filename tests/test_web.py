"""Exercise Streamlit and SQLite without a browser or API connection."""
import json
from pathlib import Path
from types import SimpleNamespace

from pptx import Presentation
from streamlit.testing.v1 import AppTest

from agent import core
from database import memory
from tools import file_manager
import rag.vector_store as store


def test_reopen_interrupted_lesson(tmp_path, monkeypatch):
    docs = tmp_path / "documents"
    docs.mkdir()
    monkeypatch.setattr(file_manager, "DOCUMENTS_DIR", docs)
    monkeypatch.setattr(memory, "DB", tmp_path / "chat.db")
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "index.db")
    deck = Presentation()
    for i in range(1, 9):
        deck.slides.add_slide(deck.slide_layouts[0]).shapes.title.text = f"Demo {i}"
    deck.save(docs / "Sample.pptx")
    calls = []

    def request(self, messages, stage, attempt=0):
        rows = json.loads(messages[-1]["content"])["sources"]
        calls.append(len(rows))
        if len(calls) == 2:
            raise RuntimeError("Simulated interruption")
        items = [dict(id=r["id"], title="Demo", explain="Example", line=1) for r in rows]
        return SimpleNamespace(content=json.dumps({"items":items}))

    monkeypatch.setattr(core.StudyAgent, "_request", request)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60).run()
    assert not app.exception
    next(b for b in app.button if b.icon == ":material/play_arrow:").click().run()
    assert not app.exception
    chat_id = app.session_state["chat_id"]
    assert len(memory.load_chat(chat_id)[-1]["sources"]) == 6
    reopened = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60).run()
    reopened.button(key="chat_" + chat_id).click().run()
    reopened.button(key="continue_lesson").click().run()
    assert not reopened.exception
    history = memory.load_chat(chat_id)
    assert [len(message["sources"]) for message in history[1::2]] == [6, 2]
    assert calls == [6, 2, 2]
