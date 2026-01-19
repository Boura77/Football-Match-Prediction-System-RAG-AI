"""Debug script to check RAG data."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.vector_store import VectorStore

store = VectorStore()

stats = store.get_collection_stats()
print(f"Matches: {stats['matches']}")
print(f"Teams: {stats['teams']}")
print(f"H2H: {stats['h2h']}")


all_matches = store.matches.get(include=["documents", "metadatas"])

print(f"\nTotal matches: {len(all_matches['documents'])}")


arsenal_matches = []
for doc, meta in zip(all_matches["documents"], all_matches["metadatas"]):
    home = meta.get("home_team", "")
    away = meta.get("away_team", "")
    
    if "Arsenal" in home or "Arsenal" in away:
        arsenal_matches.append((meta.get("date"), doc))

print(f"Arsenal matches found: {len(arsenal_matches)}")


arsenal_matches.sort(key=lambda x: x[0], reverse=True)
print("\nArsenal recent matches:")
for date, doc in arsenal_matches[:5]:
    print(f"  - {doc[:80]}...")