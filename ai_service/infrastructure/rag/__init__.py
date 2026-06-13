from .pgvector_store import PgVectorStore

vector_store = PgVectorStore()

__all__ = ["vector_store", "PgVectorStore"]
