"""Offline checks with temporary files and a simulated model."""
import os
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from pptx import Presentation
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject

from database import memory
from tools import document_manager, file_manager, powerpoint_reader
from tools.registry import TOOL_REGISTRY
from tools.schemas import TOOLS

with patch.dict(os.environ, GROQ_API_KEY="offline-test"):
    from agent.core import StudyAgent


class StudyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for module in (document_manager, file_manager, powerpoint_reader):
            self.enterContext(patch.object(module, "DOCUMENTS_DIR", root / "documents"))
        self.enterContext(patch.object(memory, "DB", root / "test.db"))
        memory.init_db()

    def test_chat_lifecycle(self):
        memory.save_turn("a", "What's C?", "A language.")
        memory.save_turn("b", "سلام", "سلام")
        memory.rename_chat("a", "C basics")
        self.assertIn(("a", "C basics"), memory.list_chats())
        self.assertEqual(memory.load_chat("a")[1]["content"], "A language.")
        memory.delete_chat("a")
        self.assertEqual(memory.load_chat("a"), [])
        self.assertEqual(memory.list_chats(), [("b", "سلام")])

    def test_slides_and_duplicate(self):
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[0])
        slide.shapes.title.text = "Loops"
        buf = BytesIO()
        deck.save(buf)
        document_manager.save_document("course.pptx", buf.getvalue())
        with self.assertRaises(FileExistsError):
            document_manager.save_document("course.pptx", buf.getvalue())
        self.assertEqual(powerpoint_reader.read_powerpoint("course.pptx", 1)["content"], "Loops")
        self.assertIn("error", powerpoint_reader.read_powerpoint("course.pptx", 2))

    def test_pdf(self):
        writer = PdfWriter()
        page = writer.add_blank_page(width=400, height=500)
        font = DictionaryObject({
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        })
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
        })
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 25 250 Td (Recursion) Tj ET")
        page[NameObject("/Contents")] = stream
        writer.add_blank_page(width=400, height=500)
        buf = BytesIO()
        writer.write(buf)
        document_manager.save_document("notes.pdf", buf.getvalue())
        self.assertIn("Recursion", document_manager.read_pdf("notes.pdf", 1)["content"])
        for page_number in (0, 2, 3):
            self.assertIn("error", document_manager.read_pdf("notes.pdf", page_number))

    def test_reject_bad_uploads(self):
        for name in ("../outside.pdf", "bad.txt", "bad.pdf"):
            with self.assertRaises(ValueError):
                document_manager.save_document(name, b"invalid")
        self.assertEqual(file_manager.list_documents(), [])

    def test_tool_names(self):
        self.assertEqual({tool["function"]["name"] for tool in TOOLS}, set(TOOL_REGISTRY))

    @patch("agent.core.client")
    def test_agent_loop(self, client):
        call = SimpleNamespace(id="1", function=SimpleNamespace(name="list_documents", arguments="{}"))
        def reply(calls, content):
            message = SimpleNamespace(tool_calls=calls, content=content)
            return SimpleNamespace(usage=None, choices=[
                SimpleNamespace(message=message, finish_reason="tool_calls" if calls else "stop")
            ])
        client.chat.completions.create.side_effect = [reply([call], None), reply([], "No files")]
        agent = StudyAgent()
        self.assertEqual(agent.chat("List files"), "No files")
        messages = client.chat.completions.create.call_args_list[1].kwargs["messages"]
        self.assertEqual(messages[-1]["content"], "[]")
        self.assertEqual(messages[-1]["tool_call_id"], "1")
        self.assertEqual(agent.messages[-1]["content"], "No files")
