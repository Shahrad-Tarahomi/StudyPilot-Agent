from zipfile import ZipFile
from xml.etree import ElementTree
from pptx import Presentation
from pypdf import PdfReader
from tools import file_manager


def slide_text(shapes):
    for shape in shapes:
        if hasattr(shape, "shapes"):
            yield from slide_text(shape.shapes)
        elif shape.has_text_frame:
            yield shape.text.strip()
        elif shape.has_table:
            for row in shape.table.rows:
                yield " | ".join(cell.text for cell in row.cells)


def read_full_document(filename):
    if filename not in file_manager.list_documents():
        raise ValueError("Unknown document")
    path = file_manager.DOCUMENTS_DIR / filename
    kind = path.suffix.lower()[1:]
    key = "section_number"
    if kind == "pptx":
        key = "slide_number"
        parts = ["\n".join(slide_text(s.shapes)) for s in Presentation(path).slides]
    elif kind == "pdf":
        key = "page_number"
        with path.open("rb") as stream:
            parts = [page.extract_text() or "" for page in PdfReader(stream).pages]
    elif kind == "txt":
        parts = [path.read_text("utf-8-sig")]
    elif kind == "docx":
        with ZipFile(path) as archive:
            root = ElementTree.fromstring(archive.read("word/document.xml"))
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        parts = ["\n".join("".join(t.text or "" for t in p.iter(ns + "t"))
                           for p in root.iter(ns + "p"))]
    else:
        raise ValueError("Unsupported file")
    return [
        {"text": text.strip(), "score": None,
         "metadata": {"filename": filename, "file_type": kind, key: i, "total_parts": len(parts)}}
        for i, text in enumerate(parts, 1) if text.strip()
    ]
