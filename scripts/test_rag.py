"""
Test RAG Retrieval Script

Run this after ingestion to verify the RAG system is working.

Usage:
    python scripts/test_rag.py
    python scripts/test_rag.py --home "Arsenal" --away "Chelsea"
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.vector_store import VectorStore
from src.rag.retrieval import Retriever


def main():
    parser = argparse.ArgumentParser(
        description="Test RAG retrieval"
    )
    parser.add_argument(
        "--home",
        type=str,
        default="Arsenal",
        help="Home team name"
    )
    parser.add_argument(
        "--away",
        type=str,
        default="Chelsea",
        help="Away team name"
    )
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print(" RAG RETRIEVAL TEST")
    print("=" * 60)
    
    # Check store stats
    store = VectorStore()
    stats = store.get_collection_stats()
    
    print(f"\nVector store stats:")
    print(f"  Matches: {stats['matches']}")
    print(f"  Teams: {stats['teams']}")
    print(f"  H2H: {stats['h2h']}")
    
    if stats['matches'] == 0:
        print("\n⚠️  No data in store. Run ingestion first:")
        print("   python scripts/ingest_historical_data.py")
        return
    
    # Test retrieval
    retriever = Retriever(vector_store=store)
    
    print(f"\n{'='*60}")
    print(f" Retrieving context for: {args.home} vs {args.away}")
    print(f"{'='*60}")
    
    # Get formatted context
    context = retriever.format_context_for_prompt(
        home_team=args.home,
        away_team=args.away,
        n_recent_matches=5,
    )
    
    print(f"\n{context}")
    
    print(f"\n{'='*60}")
    print(" TEST COMPLETE")
    print(f"{'='*60}")
    print("\nThis context would be passed to Claude for prediction.")


if __name__ == "__main__":
    main()