"""
Historical Data Ingestion Script

Run this to populate the vector store with historical match data.

Usage:
    python scripts/ingest_historical_data.py
    python scripts/ingest_historical_data.py --competitions PL CL
    python scripts/ingest_historical_data.py --competition PL --season 2023
    python scripts/ingest_historical_data.py --clear
    python scripts/ingest_historical_data.py --skip-upcoming
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.ingestion import DataIngestion
from src.rag.vector_store import VectorStore


def main():
    parser = argparse.ArgumentParser(
        description="Ingest football data into the vector store"
    )
    parser.add_argument(
        "--competitions",
        type=str,
        nargs="+",
        default=["PL", "CL"],
        help="Competition codes (default: PL CL)"
    )
    parser.add_argument(
        "--competition",
        type=str,
        default=None,
        help="Single competition code (alternative to --competitions)"
    )
    parser.add_argument(
        "--season",
        type=int,
        default=None,
        help="Season year (e.g., 2024 for 2024/25 season). Defaults to current."
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing data before ingestion"
    )
    parser.add_argument(
        "--skip-upcoming",
        action="store_true",
        help="Skip ingesting upcoming fixtures"
    )
    
    args = parser.parse_args()
    
    # Determine which competitions to ingest
    if args.competition:
        competitions = [args.competition]
    else:
        competitions = args.competitions
    
    print("\n" + "=" * 60)
    print(" FOOTBALL DATA INGESTION")
    print("=" * 60)
    print(f" Competitions: {', '.join(competitions)}")
    print(f" Include upcoming: {not args.skip_upcoming}")
    print("=" * 60)
    
    # Initialize
    store = VectorStore()
    
    # Show current stats
    stats = store.get_collection_stats()
    print(f"\nCurrent data in store:")
    print(f"  Matches: {stats['matches']}")
    print(f"  Teams: {stats['teams']}")
    print(f"  H2H: {stats['h2h']}")
    print(f"  Upcoming: {stats.get('upcoming', 0)}")
    
    # Clear if requested
    if args.clear:
        print("\n⚠️  Clearing existing data...")
        confirm = input("Type 'yes' to confirm: ")
        if confirm.lower() == 'yes':
            store.clear_all()
            print("  ✓ Data cleared")
        else:
            print("  ✗ Cancelled")
            return
    
    # Run ingestion for each competition
    ingestion = DataIngestion(vector_store=store)
    all_results = {}
    
    try:
        for comp in competitions:
            print(f"\n{'='*60}")
            print(f" Processing: {comp}")
            print(f"{'='*60}")
            
            results = ingestion.ingest_all(
                competition=comp,
                season=args.season,
                include_upcoming=not args.skip_upcoming,
            )
            all_results[comp] = results
        
        # Show final stats
        print("\n" + "=" * 60)
        print(" FINAL SUMMARY")
        print("=" * 60)
        
        final_stats = store.get_collection_stats()
        print(f"\nTotal data in store:")
        print(f"  Matches: {final_stats['matches']}")
        print(f"  Teams: {final_stats['teams']}")
        print(f"  H2H: {final_stats['h2h']}")
        print(f"  Upcoming: {final_stats.get('upcoming', 0)}")
        
        print("\nPer competition:")
        for comp, results in all_results.items():
            print(f"\n{comp}:")
            print(f"  Past Matches: {results.get('matches', 0)}")
            print(f"  Team Profiles: {results.get('teams', 0)}")
            print(f"  H2H Records: {results.get('h2h', 0)}")
            print(f"  Upcoming Matches: {results.get('upcoming', 0)}")
        
        print("\n" + "=" * 60)
        print(" ✅ INGESTION COMPLETE")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error during ingestion: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()