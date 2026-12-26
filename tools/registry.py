from tools.full_document import read_full_document
from tools.file_manager import list_documents
from tools.powerpoint_reader import read_powerpoint
from tools.document_manager import read_pdf
from rag.reranker import rerank

TOOL_REGISTRY = {
    "read_full_document": read_full_document,
    "list_documents": list_documents,
    "read_powerpoint": read_powerpoint,
    "read_pdf": read_pdf,
    "search_documents": rerank,
}
