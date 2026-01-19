"""
View sample data from ChromaDB collections.

Usage:
    python scripts/view_chroma_data.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.vector_store import VectorStore


def main():
    store = VectorStore()
    
    print("\n" + "="*60)
    print(" CHROMADB COLLECTION STATS")
    print("="*60)
    
    stats = store.get_collection_stats()
    print(f"\n📊 Total Documents:")
    print(f"   Matches: {stats['matches']}")
    print(f"   Teams: {stats['teams']}")
    print(f"   H2H: {stats['h2h']}")
    print(f"   Upcoming: {stats.get('upcoming', 0)}")
    
    # Sample Matches
    print("\n" + "="*60)
    print(" SAMPLE MATCHES (Past)")
    print("="*60)
    
    matches = store.matches.get(limit=5, include=["documents", "metadatas"])
    if matches and matches.get("documents"):
        for i, (doc, meta) in enumerate(zip(matches["documents"], matches["metadatas"]), 1):
            print(f"\n{i}. {doc[:150]}...")
            print(f"   Teams: {meta.get('home_team')} vs {meta.get('away_team')}")
            print(f"   Date: {meta.get('date')}")
            print(f"   Score: {meta.get('home_score')}-{meta.get('away_score')}")
    
    # Sample Team Profiles
    print("\n" + "="*60)
    print(" SAMPLE TEAM PROFILES")
    print("="*60)
    
    teams = store.teams.get(limit=3, include=["documents", "metadatas"])
    if teams and teams.get("documents"):
        for i, (doc, meta) in enumerate(zip(teams["documents"], teams["metadatas"]), 1):
            print(f"\n{i}. {meta.get('team_name')}")
            print(f"   {doc[:200]}...")
            print(f"   Position: {meta.get('position')}")
            print(f"   Points: {meta.get('points')}")
    
    # Sample H2H
    print("\n" + "="*60)
    print(" SAMPLE HEAD-TO-HEAD RECORDS")
    print("="*60)
    
    h2h = store.h2h.get(limit=3, include=["documents", "metadatas"])
    if h2h and h2h.get("documents"):
        for i, (doc, meta) in enumerate(zip(h2h["documents"], h2h["metadatas"]), 1):
            print(f"\n{i}. {meta.get('team_a')} vs {meta.get('team_b')}")
            print(f"   {doc[:200]}...")
    
    # Sample Upcoming Matches
    print("\n" + "="*60)
    print(" UPCOMING MATCHES")
    print("="*60)
    
    upcoming = store.get_upcoming_matches(limit=10)
    if upcoming:
        for i, match in enumerate(upcoming, 1):
            print(f"\n{i}. {match['home_team']} vs {match['away_team']}")
            print(f"   Date: {match['date']} at {match['time']}")
            print(f"   Competition: {match['competition']}")
            print(f"   Venue: {match['venue']}")
    else:
        print("\n   No upcoming matches found.")
    
    print("\n" + "="*60)
    print(" END OF SAMPLE DATA")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()