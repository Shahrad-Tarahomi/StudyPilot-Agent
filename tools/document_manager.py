from io import BytesIO
from pathlib import Path, PureWindowsPath
from pptx import Presentation
from pypdf import PdfReader

from tools.file_manager import (
    DOCUMENTS_DIR,
    list_documents
)


def save_document(filename, data):

    if (
        not filename
        or Path(filename).name != filename
        or PureWindowsPath(filename).name != filename
        or ":" in filename
        or PureWindowsPath(filename).is_reserved()
    ):
        raise ValueError("Invalid filename.")

    if not 0 < len(data) <= 25 * 1024 * 1024:
        raise ValueError("File must be between 0 and 25 MiB.")

    path = DOCUMENTS_DIR / filename

    ext = path.suffix.lower()

    if ext not in {".pdf", ".pptx"}:
        raise ValueError("Only PDF and PPTX are supported.")

    try:

        if ext == ".pdf":

            pdf = PdfReader(BytesIO(data))

            valid = (
                not pdf.is_encrypted
                and len(pdf.pages) > 0
            )

        else:

            valid = len(
                Presentation(BytesIO(data)).slides
            ) > 0

    except Exception as exc:

        raise ValueError("Cannot open this file.") from exc

    if not valid:
        raise ValueError(
            "File is empty or password-protected."
        )

    DOCUMENTS_DIR.mkdir(exist_ok=True)

    with path.open("xb") as file:
        file.write(data)

def read_pdf(filename: str, page_number: int) -> dict:

    """Extract text from a specific PDF page."""

    if (
        not isinstance(filename, str)
        or not filename.lower().endswith(".pdf")
        or filename not in list_documents()
    ):
        return {
            "error": "Select a valid PDF document."
        }

    try:

        with (DOCUMENTS_DIR / filename).open("rb") as file:

            pdf = PdfReader(file)

            if pdf.is_encrypted:
                return {
                    "error": "Password-protected PDF."
                }

            total = len(pdf.pages)

            if (
                type(page_number) is not int
                or not 1 <= page_number <= total
            ):
                return {
                    "error": "Invalid page number.",
                    "total_pages": total
                }

            page = pdf.pages[page_number - 1]

            text = page.extract_text().strip()

    except Exception:

        return {
            "error": "Could not read the PDF page."
        }

    if not text:

        return {
            "error": "No text found. This page may need OCR."
        }

    return {
        "filename": filename,
        "page_number": page_number,
        "total_pages": total,
        "content": text[:4000],
        "truncated": len(text) > 4000
    }
