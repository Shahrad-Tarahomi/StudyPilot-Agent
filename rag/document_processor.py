from pathlib import Path

from pypdf import PdfReader
from pptx import Presentation

from rag.chunker import chunk_text
from tools.file_manager import (
    DOCUMENTS_DIR,
    list_documents
)
def process_pdf(file_path: Path) -> list[dict]:

    """Extract and chunk all pages of a PDF document."""

    documents = []

    with file_path.open("rb") as file:

        reader = PdfReader(file)

        if reader.is_encrypted:
            raise ValueError("PDF is password-protected.")

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            text = page.extract_text() or ""

            if not text.strip():
                continue

            chunks = chunk_text(text)

            for index, chunk in enumerate(chunks):

                document = {
                    "id": f"{file_path.name}:{page_number}:{index}",

                    "text": chunk,

                    "metadata": {
                        "filename": file_path.name,
                        "file_type": "pdf",
                        "page_number": page_number,
                        "chunk_index": index
                    }
                }

                documents.append(document)

    return documents

def process_powerpoint(file_path: Path) -> list[dict]:

    """Extract and chunk all PowerPoint slides."""

    documents = []

    presentation = Presentation(file_path)

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        texts = []

        for shape in slide.shapes:

            if shape.has_text_frame:

                text = shape.text.strip()

                if text:
                    texts.append(text)

        full_text = "\n".join(texts)

        if not full_text:
            continue

        chunks = chunk_text(full_text)

        for index, chunk in enumerate(chunks):

            document = {
                "id": f"{file_path.name}:{slide_number}:{index}",

                "text": chunk,

                "metadata": {
                    "filename": file_path.name,
                    "file_type": "pptx",
                    "slide_number": slide_number,
                    "chunk_index": index
                }
            }

            documents.append(document)

    return documents
def process_powerpoint(file_path: Path) -> list[dict]:

    """Extract and chunk PowerPoint slides."""

    documents = []

    presentation = Presentation(file_path)

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        texts = []

        for shape in slide.shapes:

            if shape.has_text_frame:
                texts.append(shape.text)

        text = "\n".join(texts)

        if not text.strip():
            continue

        chunks = chunk_text(text)

        for index, chunk in enumerate(chunks):

            document = {
                "id": f"{file_path.name}:{slide_number}:{index}",
                "text": chunk,
                "metadata": {
                    "filename": file_path.name,
                    "file_type": "pptx",
                    "slide_number": slide_number,
                    "chunk_index": index
                }
            }

            documents.append(document)

    return documents
def process_all_documents() -> list[dict]:

    """Process all supported educational documents."""

    documents = []

    for filename in list_documents():

        file_path = DOCUMENTS_DIR / filename

        try:

            if file_path.suffix.lower() == ".pdf":

                chunks = process_pdf(file_path)

            elif file_path.suffix.lower() == ".pptx":

                chunks = process_powerpoint(file_path)

            else:
                continue

            documents.extend(chunks)

            print(
                f"[Processed] {filename} -> {len(chunks)} chunks"
            )

        except Exception as error:

            print(f"[Error] {filename}: {error}")

    return documents