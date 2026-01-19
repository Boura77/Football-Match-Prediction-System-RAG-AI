"""
Test the agentic prediction workflow.

Usage:
    python scripts/test_agent.py
    python scripts/test_agent.py --home "Arsenal" --away "Chelsea"
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent.prediction_agent import PredictionAgent


def main():
    parser = argparse.ArgumentParser(description="Test agentic prediction workflow")
    parser.add_argument("--home", type=str, default="Arsenal", help="Home team")
    parser.add_argument("--away", type=str, default="Chelsea", help="Away team")
    parser.add_argument("--no-refine", action="store_true", help="Disable auto-refinement")
    args = parser.parse_args()
    
    # Initialize agent
    agent = PredictionAgent()
    
    # Run prediction
    result = agent.predict(
        home_team=args.home,
        away_team=args.away,
        auto_refine=not args.no_refine,
    )
    
    # Display result
    print("\n" + "="*60)
    print(" 📊 FINAL RESULT")
    print("="*60)
    print(f"\nMatch: {result['home_team']} vs {result['away_team']}")
    print(f"Quality Score: {result['quality_score']}/10")
    print(f"Was Refined: {'Yes' if result['was_refined'] else 'No'}")
    print(f"\n{result['prediction']}")


if __name__ == "__main__":
    main()