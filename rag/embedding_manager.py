
from sentence_transformers import SentenceTransformer


class EmbeddingManager:

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        print("Loading embedding model...")
        self.model = SentenceTransformer(model_name)
        print("Embedding model loaded successfully!")

    def generate_embeddings(self, texts):
        """Convert text into numerical vectors."""
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=True
        )

        return embeddings
