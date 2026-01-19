"""
Test the prompt templates with Claude.

Usage:
    python scripts/test_prompts.py
    python scripts/test_prompts.py --home "Arsenal" --away "Chelsea"
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import anthropic
from src.config import get_config
from src.rag.retrieval import Retriever
from src.prompts.templates import (
    get_context_summary_prompt,
    get_matchup_analysis_prompt,
    get_prediction_prompt,
)


def call_claude(prompt: str) -> str:
    """Call Claude API and return response."""
    config = get_config()
    client = anthropic.Anthropic(api_key=config.anthropic.api_key)
    
    message = client.messages.create(
        model=config.anthropic.model,
        max_tokens=1024,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return message.content[0].text


def main():
    parser = argparse.ArgumentParser(description="Test prediction prompts")
    parser.add_argument("--home", type=str, default="Arsenal", help="Home team")
    parser.add_argument("--away", type=str, default="Chelsea", help="Away team")
    args = parser.parse_args()
    
    home_team = args.home
    away_team = args.away
    competition = "Premier League"
    match_date = "Next Matchday"
    
    print("\n" + "=" * 60)
    print(f" PREDICTION: {home_team} vs {away_team}")
    print("=" * 60)
    
    # Step 1: Get RAG context
    print("\n[Step 1] Retrieving context from RAG...")
    retriever = Retriever()
    rag_context = retriever.format_context_for_prompt(home_team, away_team)
    print("✓ Context retrieved")
    
    # Step 2: Summarize context
    print("\n[Step 2] Summarizing context...")
    summary_prompt = get_context_summary_prompt(rag_context, home_team, away_team)
    context_summary = call_claude(summary_prompt)
    print("✓ Context summarized")
    print(f"\n{context_summary}")
    
    # Step 3: Analyze matchup
    print("\n" + "-" * 60)
    print("[Step 3] Analyzing matchup...")
    analysis_prompt = get_matchup_analysis_prompt(
        home_team, away_team, competition, match_date, context_summary
    )
    matchup_analysis = call_claude(analysis_prompt)
    print("✓ Matchup analyzed")
    print(f"\n{matchup_analysis}")
    
    # Step 4: Generate prediction
    print("\n" + "-" * 60)
    print("[Step 4] Generating prediction...")
    prediction_prompt = get_prediction_prompt(
        home_team, away_team, competition, matchup_analysis
    )
    prediction = call_claude(prediction_prompt)
    print("✓ Prediction generated")
    print(f"\n{prediction}")
    
    print("\n" + "=" * 60)
    print(" PREDICTION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()