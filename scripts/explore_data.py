"""
Data Exploration Script

Run this script to explore the Football-Data.org API and understand 
the data schemas before building the RAG system.

Usage:
    python scripts/explore_data.py

Requires:
    - FOOTBALL_DATA_API_KEY set in .env file
"""

import json
import sys
from pathlib import Path
from datetime import datetime


sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.api_client import FootballDataClient
from src.utils.helpers import format_match_for_display, competition_name


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)


def explore_competitions(client: FootballDataClient) -> None:
    """Explore available competitions."""
    print_section("AVAILABLE COMPETITIONS")
    
    competitions = client.get_competitions()
    
    target_codes = ["PL", "CL", "EL", "BL1", "SA", "PD", "FL1"]
    
    for comp in competitions:
        if comp.get("code") in target_codes:
            print(f"  • {comp['name']} ({comp['code']})")
            print(f"    Area: {comp.get('area', {}).get('name', 'N/A')}")
            print(f"    Current Season: {comp.get('currentSeason', {}).get('startDate', 'N/A')}")
            print()


def explore_premier_league(client: FootballDataClient) -> None:
    """Explore Premier League data."""
    print_section("PREMIER LEAGUE - CURRENT STANDINGS")
    
    standings = client.get_standings("PL")
    
    if standings:
        # Get the main table (index 0 is usually TOTAL)
        table = standings[0].get("table", [])
        
        print(f"\n  {'Pos':<4} {'Team':<25} {'P':<4} {'W':<4} {'D':<4} {'L':<4} {'GD':<5} {'Pts':<4}")
        print("  " + "-" * 55)
        
        for entry in table[:10]:  # Top 10
            print(
                f"  {entry['position']:<4} "
                f"{entry['team']['shortName']:<25} "
                f"{entry['playedGames']:<4} "
                f"{entry['won']:<4} "
                f"{entry['draw']:<4} "
                f"{entry['lost']:<4} "
                f"{entry['goalDifference']:<5} "
                f"{entry['points']:<4}"
            )


def explore_upcoming_matches(client: FootballDataClient) -> None:
    """Explore upcoming fixtures."""
    print_section("UPCOMING PREMIER LEAGUE MATCHES (Next 7 Days)")
    
    matches = client.get_upcoming_matches("PL", days_ahead=7)
    
    if not matches:
        print("  No upcoming matches found.")
        return
    
    for match in matches[:10]:
        home = match.get("homeTeam", {}).get("shortName", "Home")
        away = match.get("awayTeam", {}).get("shortName", "Away")
        date = match.get("utcDate", "")
        matchday = match.get("matchday", "?")
        
        if date:
            date_obj = datetime.fromisoformat(date.replace("Z", "+00:00"))
            date_str = date_obj.strftime("%a %d %b, %H:%M")
        else:
            date_str = "TBD"
        
        print(f"  Matchday {matchday}: {home} vs {away}")
        print(f"             {date_str}")
        print()


def explore_recent_results(client: FootballDataClient) -> None:
    """Explore recent finished matches."""
    print_section("RECENT PREMIER LEAGUE RESULTS")
    
    matches = client.get_finished_matches("PL")
    
    
    matches_sorted = sorted(
        matches, 
        key=lambda x: x.get("utcDate", ""),
        reverse=True
    )[:10]
    
    for match in matches_sorted:
        print(f"  {format_match_for_display(match)}")


def explore_team_details(client: FootballDataClient) -> None:
    """Explore team data."""
    print_section("PREMIER LEAGUE TEAMS")
    
    teams = client.get_teams("PL")
    
    print(f"\n  Found {len(teams)} teams\n")
    
    for team in teams[:5]:  
        print(f"  {team['name']}")
        print(f"    ID: {team['id']}")
        print(f"    Short Name: {team.get('shortName', 'N/A')}")
        print(f"    Stadium: {team.get('venue', 'N/A')}")
        print(f"    Coach: {team.get('coach', {}).get('name', 'N/A')}")
        print()


def explore_head_to_head(client: FootballDataClient) -> None:
    """Explore head-to-head data for an upcoming match."""
    print_section("HEAD-TO-HEAD EXAMPLE")
    
    
    matches = client.get_upcoming_matches("PL", days_ahead=14)
    
    if not matches:
        print("  No upcoming matches to analyze.")
        return
    
    match = matches[0]
    match_id = match["id"]
    home = match.get("homeTeam", {}).get("shortName", "Home")
    away = match.get("awayTeam", {}).get("shortName", "Away")
    
    print(f"\n  Analyzing: {home} vs {away}\n")
    
    try:
        h2h = client.get_head_to_head(match_id, limit=5)
        
        aggregates = h2h.get("aggregates", {})
        print(f"  Total Meetings: {aggregates.get('numberOfMatches', 0)}")
        print(f"  {home} Wins: {aggregates.get('homeTeam', {}).get('wins', 0)}")
        print(f"  {away} Wins: {aggregates.get('awayTeam', {}).get('wins', 0)}")
        print(f"  Draws: {aggregates.get('homeTeam', {}).get('draws', 0)}")
        
        print("\n  Recent Meetings:")
        for past_match in h2h.get("matches", [])[:5]:
            print(f"    {format_match_for_display(past_match)}")
            
    except Exception as e:
        print(f"  Could not fetch H2H: {e}")


def explore_match_details(client: FootballDataClient) -> None:
    """Explore detailed match data structure."""
    print_section("MATCH DATA STRUCTURE")
    
    matches = client.get_finished_matches("PL")
    
    if not matches:
        print("  No matches found.")
        return
    
    
    match = sorted(
        matches,
        key=lambda x: x.get("utcDate", ""),
        reverse=True
    )[0]
    
    print("\n  Sample match object keys:")
    for key in match.keys():
        print(f"    • {key}")
    
    print("\n  Score structure:")
    print(json.dumps(match.get("score", {}), indent=4))
    
    print("\n  Home team structure:")
    print(json.dumps(match.get("homeTeam", {}), indent=4))


def explore_champions_league(client: FootballDataClient) -> None:
    """Explore Champions League data."""
    print_section("CHAMPIONS LEAGUE")
    
    try:
        standings = client.get_standings("CL")
        
        if standings:
            print("\n  Champions League standings available")
            print(f"  Number of groups/tables: {len(standings)}")
        
        matches = client.get_upcoming_matches("CL", days_ahead=30)
        print(f"  Upcoming CL matches (next 30 days): {len(matches)}")
        
        for match in matches[:5]:
            home = match.get("homeTeam", {}).get("shortName", "Home")
            away = match.get("awayTeam", {}).get("shortName", "Away")
            date = match.get("utcDate", "")[:10]
            print(f"    {date}: {home} vs {away}")
            
    except Exception as e:
        print(f"  Error fetching CL data: {e}")
        print("  (Champions League may require higher API tier)")


def main():
    """Run all data exploration."""
    print("\n" + "=" * 60)
    print(" FOOTBALL DATA EXPLORATION")
    print(" Exploring Football-Data.org API")
    print("=" * 60)
    
    try:
        client = FootballDataClient()
        print("\n✓ API client initialized successfully")
    except ValueError as e:
        print(f"\n✗ Error: {e}")
        print("\nPlease ensure FOOTBALL_DATA_API_KEY is set in your .env file")
        return
    
    try:
        
        explore_competitions(client)
        explore_premier_league(client)
        explore_upcoming_matches(client)
        explore_recent_results(client)
        explore_team_details(client)
        explore_head_to_head(client)
        explore_match_details(client)
        explore_champions_league(client)
        
        print_section("EXPLORATION COMPLETE")
        print("\n  You now have a good understanding of the data available.")
        print("  Next steps:")
        print("    1. Design ChromaDB collections based on data structure")
        print("    2. Create ingestion scripts for historical data")
        print("    3. Build retrieval queries for prediction context")
        print()
        
    except Exception as e:
        print(f"\n✗ Error during exploration: {e}")
        raise


if __name__ == "__main__":
    main()
