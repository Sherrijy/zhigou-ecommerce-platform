import json
import os
from typing import List, Dict, Optional

from dotenv import load_dotenv
from sqlalchemy import text

from infrastructure.database import db_instance
from .embedding import EmbeddingService

load_dotenv()

EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIMENSION", "1536"))


class PgVectorStore:
    """PostgreSQL pgvector FAQ 存储与检索。"""

    def __init__(self):
        self.embedding_service = EmbeddingService()

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        embedding = self.embedding_service.embed([query])[0]
        if len(embedding) != EMBEDDING_DIM:
            raise ValueError(
                f"Embedding 维度 {len(embedding)} 与配置 EMBEDDING_DIMENSION={EMBEDDING_DIM} 不一致"
            )
        vec_str = "[" + ",".join(str(x) for x in embedding) + "]"

        sql = text("""
            SELECT question, answer,
                   (embedding <=> CAST(:vec AS vector)) AS distance
            FROM customer_service.faq_embeddings
            ORDER BY embedding <=> CAST(:vec AS vector)
            LIMIT :top_k
        """)

        session = db_instance.get_session()
        try:
            rows = session.execute(sql, {"vec": vec_str, "top_k": top_k}).fetchall()
            return [
                {
                    "question": row[0],
                    "answer": row[1],
                    "distance": float(row[2]),
                }
                for row in rows
            ]
        finally:
            db_instance.close_session(session)

    def clear_all(self):
        session = db_instance.get_session()
        try:
            session.execute(text("DELETE FROM customer_service.faq_embeddings"))
            session.commit()
        finally:
            db_instance.close_session(session)

    def add_documents(self, documents: List[Dict[str, str]]) -> int:
        if not documents:
            return 0

        questions = [d["question"] for d in documents]
        embeddings = self.embedding_service.embed(questions)

        session = db_instance.get_session()
        try:
            for doc, emb in zip(documents, embeddings):
                vec_str = "[" + ",".join(str(x) for x in emb) + "]"
                session.execute(
                    text("""
                        INSERT INTO customer_service.faq_embeddings (question, answer, embedding, metadata)
                        VALUES (:question, :answer, CAST(:embedding AS vector), CAST(:metadata AS jsonb))
                    """),
                    {
                        "question": doc["question"],
                        "answer": doc["answer"],
                        "embedding": vec_str,
                        "metadata": json.dumps({}),
                    },
                )
            session.commit()
            return len(documents)
        finally:
            db_instance.close_session(session)

    def load_faq_from_file(self, file_path: str) -> List[Dict[str, str]]:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def count(self) -> int:
        session = db_instance.get_session()
        try:
            row = session.execute(
                text("SELECT COUNT(*) FROM customer_service.faq_embeddings")
            ).fetchone()
            return int(row[0]) if row else 0
        finally:
            db_instance.close_session(session)
