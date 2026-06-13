"""将 data/faq.json 写入 PostgreSQL pgvector。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from infrastructure.database import init_database
from infrastructure.rag import vector_store


def main():
    init_database()
    faq_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).parent.parent / "data" / "faq.json"
    )
    docs = vector_store.load_faq_from_file(str(faq_path))
    vector_store.clear_all()
    count = vector_store.add_documents(docs)
    print(f"已导入 {count} 条 FAQ，当前总数: {vector_store.count()}")


if __name__ == "__main__":
    main()
