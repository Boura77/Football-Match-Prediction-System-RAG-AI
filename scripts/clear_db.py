"""Clear ChromaDB collections."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.vector_store import VectorStore

store = VectorStore()

print("\n⚠️  WARNING: This will delete all data!")
confirm = input("Type 'yes' to continue: ")

if confirm.lower() == "yes":
    store.clear_all()
    print("✅ All collections cleared")
else:
    print("❌ Cancelled")