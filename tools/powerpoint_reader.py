from pptx import Presentation
from tools.file_manager import DOCUMENTS_DIR
def read_powerpoint(
    filename: str,
    slide_number: int
) -> dict:

    """Extract text from a specific PowerPoint slide."""

    file_path = DOCUMENTS_DIR / filename

    if file_path.name != filename or file_path.is_symlink():
        return {"error": "Invalid filename."}

    if not file_path.is_file():
        return {"error": "File not found."}

    if file_path.suffix.lower() != ".pptx":
        return {"error": "Invalid file format."}

    presentation = Presentation(file_path)

    total_slides = len(presentation.slides)

    if not 1 <= slide_number <= total_slides:
        return {
            "error": "Invalid slide number.",
            "total_slides": total_slides
        }

    slide = presentation.slides[slide_number - 1]

    texts = []

    for shape in slide.shapes:

        if shape.has_text_frame:

            text = shape.text.strip()

            if text:
                texts.append(text)

    return {
        "filename": filename,
        "slide_number": slide_number,
        "total_slides": total_slides,
        "content": "\n".join(texts)
    }
