from pathlib import Path

import numpy as np

from rag.document_processor import (
    process_pdf,
    process_powerpoint
)

from rag.embeddings import (
    embed_documents,
    get_embedding_model
)

from rag.vector_store import (
    initialize_database,
    add_embeddings
)


def index_document(
    file_path: Path,
    progress_callback=None
):

    """Process and index a single document."""

    initialize_database()

    extension = file_path.suffix.lower()

    if extension == ".pdf":

        documents = process_pdf(file_path)

    elif extension == ".pptx":

        documents = process_powerpoint(file_path)

    else:

        raise ValueError("Unsupported file format.")

    if not documents:
        raise ValueError("No readable text found.")

    model = get_embedding_model()

    total = len(documents)

    batch_size = 16

    all_vectors = []

    for start in range(0, total, batch_size):

        batch = documents[start:start + batch_size]

        texts = [
            document["text"]
            for document in batch
        ]

        for text in texts:

            tokens = model.tokenizer.encode(
                "passage: " + text,
                truncation=False
            )

            if len(tokens) > model.max_seq_length:
                raise ValueError("Chunk exceeds token limit.")

        vectors = embed_documents(texts)

        all_vectors.append(vectors)

        if progress_callback:

            completed = min(start + batch_size, total)

            progress_callback(completed / total * 0.95)

    vectors = np.vstack(all_vectors)

    add_embeddings(documents, vectors)

    if progress_callback:
        progress_callback(1.0)

    return total
