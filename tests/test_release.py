"""Exercise the public build with generated slides and simulated responses."""
import json
from types import SimpleNamespace
from unittest.mock import Mock

import httpx2
import pytest
from pptx import Presentation
from openai import APIStatusError

from agent import core, requests
from agent.routing import apply_range, select_tools
from config import settings
from database import memory
from tools import file_manager


@pytest.mark.parametrize("provider", ["groq", "gapgpt"])
def test_provider_isolation(provider):
    env = {"AI_PROVIDER": provider, "GROQ_API_KEY": "one",
           "GAPGPT_API_KEY": "two", "GAPGPT_MODEL": "test"}
    assert settings(env)[2] == ("one" if provider == "groq" else "two")
    del env[provider.upper()+"_API_KEY"]
    with pytest.raises(RuntimeError):
        settings(env)


@pytest.mark.parametrize("status,header,expected", [
    (429, "2", 3), (429, "1000", 1), (503, "bad", 3), (401, "", 1)
])
def test_retry_limit(status, header, expected, monkeypatch):
    client = Mock()
    response = httpx2.Response(status, headers={"retry-after": header},
                               request=httpx2.Request("POST", "https://example.test/"))
    create = client.chat.completions.create
    create.side_effect = APIStatusError("test", response=response, body=None)
    sleep = Mock()
    monkeypatch.setattr(requests, "time", SimpleNamespace(sleep=sleep))
    with pytest.raises(APIStatusError):
        requests.complete(client)
    assert create.call_count == expected
    assert sleep.call_count == expected-1


@pytest.mark.parametrize("text,first,last", [
    ("از اسلاید ۴۹ به بعد", 49, 9999),
    ("slide 2 ta 6", 2, 6), ("تا اسلاید ۴۸", 1, 48)
])
def test_explicit_ranges(text, first, last):
    selected = apply_range([("read_powerpoint", {"filename":"example.pptx"})], text)
    assert selected == [("teach_lecture", {"filename":"example.pptx",
                        "start_slide": first, "end_slide": last})]


def test_checkpoint_and_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(file_manager, "DOCUMENTS_DIR", tmp_path)
    monkeypatch.setattr(memory, "DB", tmp_path/"local.db")
    memory.init_db()
    name = "demo.pptx"
    deck = Presentation()
    for i in range(1, 56):
        deck.slides.add_slide(deck.slide_layouts[0]).shapes.title.text = f"Topic {i}"
    deck.save(tmp_path/name)

    def simulate(messages, stage, attempt=0):
        rows = json.loads(messages[-1]["content"])["sources"]
        if interrupt and rows[0]["lines"]["1"] == "Topic 49":
            raise RuntimeError("offline")
        items = [dict(id=r["id"], line=1, title="Example",
                      explain=r["lines"]["1"], example="") for r in rows]
        return SimpleNamespace(content=json.dumps({"items":items}))

    turn_id = None
    def save(text, refs):
        nonlocal turn_id
        turn_id = memory.checkpoint_turn("chat", "teach", text, refs, turn_id)

    interrupt = True
    tutor = core.StudyAgent()
    monkeypatch.setattr(tutor, "_request", simulate)
    with pytest.raises(RuntimeError, match="offline"):
        tutor.chat("teach", lesson_file=name, checkpoint=save)
    history = memory.load_chat("chat")
    assert len(history) == 2
    refs = history[-1]["sources"]
    progress = refs[0]["lesson_progress"]
    assert len(refs) == 48 and progress["next"] == 49
    interrupt = False
    restored = core.StudyAgent()
    monkeypatch.setattr(restored, "_request", simulate)
    restored.chat("continue", lesson_file=name, start=progress["next"],
                  remaining=progress["pending"])
    assert [r["metadata"]["slide_number"] for r in restored.last_sources] == list(range(49,56))
    with pytest.raises(RuntimeError):
        memory.checkpoint_turn("other", "teach", "wrong", [], turn_id)
    assert memory.load_chat("chat") == history


def test_reject_invalid_slide():
    call = SimpleNamespace(function=SimpleNamespace(name="teach_lecture",
        arguments=json.dumps({"filename":"x.pdf","start_slide":-1})))
    with pytest.raises(ValueError):
        select_tools([call], ["x.pdf"])
