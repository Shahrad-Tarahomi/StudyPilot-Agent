import json
from types import SimpleNamespace as Obj
import pytest
from tools import file_manager
from tools.full_document import read_full_document
from agent.routing import select_tools


def call(name, **args):
    return Obj(function=Obj(name=name, arguments=json.dumps(args)))


@pytest.mark.parametrize("filename", ["../private.txt", ".env", "missing.pptx"])
def test_unknown(filename):
    with pytest.raises(ValueError):
        select_tools([call("read_full_document", filename=filename)], ["a.txt"])


def test_invalid_slide():
    with pytest.raises(ValueError):
        select_tools([call("read_powerpoint", filename="a.pptx", slide_number=True)], ["a.pptx"])


@pytest.mark.parametrize("followup", ["کلشو بگو", "از اول تا آخر درس بده", "hamasho begu"])
def test_followup(tmp_path, monkeypatch, followup):
    from agent import core
    from pptx import Presentation
    monkeypatch.setattr(file_manager, "DOCUMENTS_DIR", tmp_path)
    name = "Lecture 02 - Algorithm Design.pptx"
    deck = Presentation()
    for title in ["Algorithm", "Factorial"]:
        deck.slides.add_slide(deck.slide_layouts[0]).shapes.title.text = title
    deck.save(tmp_path / name)
    def create(**kwargs):
        messages = kwargs["messages"]
        if "tools" in kwargs:
            assert messages[-3]["content"] == "lecture 2 رو توضیح بده"
            assert messages[-1]["content"] == followup
            assert name in messages[0]["content"]
            msg = Obj(tool_calls=[call("read_full_document", filename=name)], content=None)
            reason = "tool_calls"
        else:
            data = json.loads(messages[-1]["content"])
            assert data["whole_document"]
            assert [s["text"] for s in data["sources"]] == ["Algorithm", "Factorial"]
            msg = Obj(content=json.dumps({"answer":"فاکتوریل [S2]",
                "citations":[{"id":2,"quote":"Factorial"}]}), tool_calls=None)
            reason = "stop"
        return Obj(choices=[Obj(message=msg,finish_reason=reason)], usage=Obj(total_tokens=5))
    monkeypatch.setattr(core, "client", Obj(chat=Obj(completions=Obj(create=create))))
    agent = core.StudyAgent()
    agent.messages.extend([{"role":"user","content":"lecture 2 رو توضیح بده"},
                           {"role":"assistant","content":"کدام بخش؟"}])
    assert agent.chat(followup) == "فاکتوریل [S1]"
    assert agent.last_sources[0]["metadata"]["slide_number"] == 2
    assert agent.last_tokens == 10


def test_restored_context():
    from agent.core import StudyAgent
    msg = StudyAgent.history_message({"role":"assistant", "content":"response",
        "sources":[{"metadata":{"filename":"Lecture 08.pptx","slide_number":43},
                    "text":"private excerpt"}]})
    assert "Lecture 08.pptx" in msg["content"] and "43" in msg["content"]
    assert "private excerpt" not in msg["content"]


def test_changed_target():
    from agent.routing import retrieve, TOOL_REGISTRY
    names = ["Lecture 02.pptx", "Lecture 08.pptx"]
    selected = select_tools([call("read_powerpoint", filename=names[1], slide_number=43)], names)
    assert selected == [("read_powerpoint", {"filename": names[1], "slide_number":43})]


@pytest.mark.parametrize("text, expected", [
    ("lecture 8 az slide 58 be bad", (58, 9999)),
    ("lecture 8 ta slide 48", (1, 48)),
    ("اسلاید ۱۰ تا ۲۰", (10, 20)),
    ("slide 58 ro tozih bde", None),
])
def test_slide_range(text, expected):
    from agent.routing import slide_range
    assert slide_range(text) == expected
