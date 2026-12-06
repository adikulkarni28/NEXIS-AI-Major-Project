
import chromadb
import re


class VectorStore:

    def __init__(
        self,
        user_id="default",
        persist_directory="database/chroma_db"
    ):

        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        # Create a separate collection for each user
        safe_user_id = re.sub(
            r"[^a-zA-Z0-9_]",
            "_",
            str(user_id)
        )

        collection_name = f"nexis_user_{safe_user_id}"

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        print(
            f"ChromaDB connected successfully for user: {user_id}"
        )

    def add_documents(self, chunks, embeddings):
        """Store text chunks, embeddings and page metadata."""

        ids = [
            f"chunk_{i}"
            for i in range(len(chunks))
        ]

        documents = [
            chunk["text"]
            for chunk in chunks
        ]

        metadatas = [
            {"page": chunk["page"]}
            for chunk in chunks
        ]

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(
            f"Successfully stored {len(chunks)} chunks!"
        )

    def search(self, query_embedding, top_k=5):
        """Find relevant text chunks for this user."""

        results = self.collection.query(
            query_embeddings=[
                query_embedding.tolist()
            ],
            n_results=top_k
        )

        return results
