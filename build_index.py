from rag.document_processor import process_all_documents

from rag.embeddings import (
    embed_documents,
    get_embedding_model
)

from rag.vector_store import (
    initialize_database,
    save_embeddings
)


def main():

    print("Initializing database...")

    initialize_database()

    print("Processing documents...")

    documents = process_all_documents()

    if not documents:
        print("No documents found.")
        return

    print(f"Total chunks: {len(documents)}")

    texts = [
        document["text"]
        for document in documents
    ]

    model = get_embedding_model()

    print("Checking token limits...")

    for document in documents:

        tokens = model.tokenizer.encode(
            "passage: " + document["text"],
            truncation=False
        )

        if len(tokens) > model.max_seq_length:

            raise ValueError(
                f"Chunk too long: {document['id']} "
                f"({len(tokens)} tokens)"
            )

    print("Generating embeddings...")

    vectors = embed_documents(texts)

    print("Saving embeddings...")

    save_embeddings(documents, vectors)

    print("Index created successfully!")

    print(f"Vectors shape: {vectors.shape}")


if __name__ == "__main__":
    main()
