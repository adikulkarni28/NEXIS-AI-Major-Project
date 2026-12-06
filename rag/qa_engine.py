
import ollama

from rag.embedding_manager import EmbeddingManager
from rag.vector_store import VectorStore


class QAEngine:

    def __init__(self, user_id="default"):

        self.embedding_manager = EmbeddingManager()

        # Connect to the logged-in user's collection
        self.vector_store = VectorStore(
            user_id=user_id
        )

        self.model_name = "llama3.2"

    def answer_question(self, question, chat_history=None):

        """Answer questions using the user's documents and chat history."""

        chat_history = chat_history or []

        history_context = ""

        for message in chat_history:
            history_context += (
                f"{message['role']}: {message['content']}\n"
            )

        search_query = (
            history_context
            + "\nCurrent question: "
            + question
        )

        query_embedding = self.embedding_manager.generate_embeddings(
            [search_query]
        )[0]

        results = self.vector_store.search(
            query_embedding,
            top_k=5
        )

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]

        context = ""

        for document, metadata in zip(documents, metadatas):
            context += (
                f"\n[Source: Page {metadata['page']}]\n"
                f"{document}\n"
            )

        prompt = f"""
You are NEXIS AI, an education and technical knowledge assistant.

Use the conversation history to understand follow-up questions.

Answer factual questions using only the supplied document context.
Do not invent information.

If the answer is unavailable, say:
"The uploaded document does not contain enough information to answer this question."

Conversation History:
{history_context}

Document Context:
{context}

Current Question:
{question}

Give a clear answer and include the source page number.
"""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]
