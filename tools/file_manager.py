from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DOCUMENTS_DIR = BASE_DIR / "documents"

SUPPORTED_EXTENSIONS = {".pdf", ".pptx", ".docx", ".txt"}


def list_documents() -> list[str]:
    """List available educational documents."""

    DOCUMENTS_DIR.mkdir(exist_ok=True)

    documents = []

    for file in DOCUMENTS_DIR.iterdir():

        if file.is_file() and not file.is_symlink():

            if file.suffix.lower() in SUPPORTED_EXTENSIONS:
                documents.append(file.name)

    return sorted(documents)