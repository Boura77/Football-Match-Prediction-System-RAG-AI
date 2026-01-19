"""
Data Ingestion Module

Converts football API data into text documents for the vector store.
"""

from datetime import datetime
from typing import Optional

from src.utils.api_client import FootballDataClient
from src.utils.helpers import parse_match_result, extract_team_form
from src.rag.vector_store import VectorStore


class DataIngestion:
    """
    Handles converting API data into documents and storing them.
    """
    
    def __init__(
        self,
        api_client: Optional[FootballDataClient] = None,
        vector_store: Optional[VectorStore] = None,
    ):
        """
        Initialize the ingestion pipeline.
        
        Args:
            api_client: Football API client (creates new if not provided)
            vector_store: Vector store instance (creates new if not provided)
        """
        self.api = api_client or FootballDataClient()
        self.store = vector_store or VectorStore()
    
    # -------------------------------------------------------------------------
    # Document Formatters
    # -------------------------------------------------------------------------
    
    def format_match_document(self, match: dict) -> str:
        """
        Convert a match API response to a text document.
        
        Args:
            match: Match object from API
            
        Returns:
            Formatted text description
        """
        home_team = match.get("homeTeam", {}).get("name", "Unknown")
        away_team = match.get("awayTeam", {}).get("name", "Unknown")
        
        # Parse date
        date_str = match.get("utcDate", "")
        if date_str:
            date_obj = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            date_formatted = date_obj.strftime("%d %B %Y")
        else:
            date_formatted = "Unknown date"
        
        # Get score
        score = match.get("score", {}).get("fullTime", {})
        home_score = score.get("home", 0)
        away_score = score.get("away", 0)
        
        # Get competition
        competition = match.get("competition", {}).get("name", "Unknown")
        
        # Get venue
        venue = match.get("venue", "Unknown venue")
        
        # Get matchday
        matchday = match.get("matchday", "")
        matchday_str = f"Matchday {matchday}. " if matchday else ""
        
        # Determine result
        result = parse_match_result(home_score, away_score)
        if result == "home":
            result_text = f"{home_team} won"
        elif result == "away":
            result_text = f"{away_team} won"
        else:
            result_text = "Draw"
        
        document = (
            f"{home_team} vs {away_team} on {date_formatted}. "
            f"Result: {home_score}-{away_score} ({result_text}). "
            f"Competition: {competition}. {matchday_str}"
            f"Venue: {venue}."
        )
        
        return document
    
    def format_match_metadata(self, match: dict) -> dict:
        """
        Extract metadata from a match for filtering.
        
        Args:
            match: Match object from API
            
        Returns:
            Metadata dictionary
        """
        score = match.get("score", {}).get("fullTime", {})
        home_score = score.get("home", 0)
        away_score = score.get("away", 0)
        
        return {
            "home_team": match.get("homeTeam", {}).get("name", "Unknown"),
            "away_team": match.get("awayTeam", {}).get("name", "Unknown"),
            "home_team_id": match.get("homeTeam", {}).get("id", 0),
            "away_team_id": match.get("awayTeam", {}).get("id", 0),
            "home_score": home_score,
            "away_score": away_score,
            "result": parse_match_result(home_score, away_score),
            "competition": match.get("competition", {}).get("code", ""),
            "matchday": match.get("matchday", 0),
            "date": match.get("utcDate", "")[:10],  # YYYY-MM-DD
        }
    
    def format_upcoming_match_document(self, match: dict) -> str:
            """
            Convert an upcoming match to a text document.
            
            Args:
                match: Match object from API
                
            Returns:
                Formatted text description
            """
            home_team = match.get("homeTeam", {}).get("name", "Unknown")
            away_team = match.get("awayTeam", {}).get("name", "Unknown")
            
            # Parse date
            date_str = match.get("utcDate", "")
            if date_str:
                date_obj = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                date_formatted = date_obj.strftime("%A, %d %B %Y")
                time_formatted = date_obj.strftime("%H:%M")
            else:
                date_formatted = "Unknown date"
                time_formatted = "Unknown time"
            
            competition = match.get("competition", {}).get("name", "Unknown")
            venue = match.get("venue", "Unknown venue")
            matchday = match.get("matchday", "")
            matchday_str = f"Matchday {matchday}" if matchday else ""
            
            document = (
                f"{home_team} vs {away_team} on {date_formatted} at {time_formatted}. "
                f"Competition: {competition}. {matchday_str}. "
                f"Venue: {venue}."
            )
            
            return document

    def format_upcoming_match_metadata(self, match: dict) -> dict:
            """
            Extract metadata from an upcoming match.
            
            Args:
                match: Match object from API
                
            Returns:
                Metadata dictionary
            """
            date_str = match.get("utcDate", "")
            date_only = date_str[:10] if date_str else ""
            time_only = date_str[11:16] if len(date_str) > 11 else ""
            
            return {
                "match_id": str(match.get("id", 0)),
                "home_team": match.get("homeTeam", {}).get("name", "Unknown"),
                "away_team": match.get("awayTeam", {}).get("name", "Unknown"),
                "home_team_id": match.get("homeTeam", {}).get("id", 0),
                "away_team_id": match.get("awayTeam", {}).get("id", 0),
                "competition": match.get("competition", {}).get("code", ""),
                "matchday": match.get("matchday", 0),
                "date": date_only,
                "time": time_only,
                "venue": match.get("venue", "Unknown venue"),
                "status": match.get("status", "SCHEDULED"),
            }   
    
    def format_team_document(self, team: dict, standings_entry: dict, recent_matches: list) -> str:
        """
        Convert team data to a profile document.
        
        Args:
            team: Team object from API
            standings_entry: Team's entry in standings table
            recent_matches: List of recent match objects
            
        Returns:
            Formatted text description
        """
        name = team.get("name", "Unknown")
        
        # Standings info
        position = standings_entry.get("position", "?")
        points = standings_entry.get("points", 0)
        played = standings_entry.get("playedGames", 0)
        won = standings_entry.get("won", 0)
        drawn = standings_entry.get("draw", 0)
        lost = standings_entry.get("lost", 0)
        goals_for = standings_entry.get("goalsFor", 0)
        goals_against = standings_entry.get("goalsAgainst", 0)
        goal_diff = standings_entry.get("goalDifference", 0)
        
        # Form
        form_str = standings_entry.get("form", "")
        if not form_str and recent_matches:
            team_id = team.get("id")
            form_list = extract_team_form(recent_matches, team_id, last_n=5)
            form_str = "".join(form_list)
        
        document = (
            f"{name} current season stats. "
            f"League position: {position} with {points} points from {played} games. "
            f"Record: {won} wins, {drawn} draws, {lost} losses. "
            f"Goals: {goals_for} scored, {goals_against} conceded (GD: {goal_diff:+d}). "
            f"Recent form: {form_str}."
        )
        
        return document
    
    def format_team_metadata(self, team: dict, standings_entry: dict) -> dict:
        """
        Extract team metadata for filtering.
        
        Args:
            team: Team object from API
            standings_entry: Team's entry in standings table
            
        Returns:
            Metadata dictionary
        """
        return {
            "team_name": team.get("name", "Unknown"),
            "team_id": team.get("id", 0),
            "position": standings_entry.get("position", 0),
            "points": standings_entry.get("points", 0),
            "played": standings_entry.get("playedGames", 0),
            "won": standings_entry.get("won", 0),
            "drawn": standings_entry.get("draw", 0),
            "lost": standings_entry.get("lost", 0),
            "goals_for": standings_entry.get("goalsFor", 0),
            "goals_against": standings_entry.get("goalsAgainst", 0),
        }
    
    def format_h2h_document(self, team_a: str, team_b: str, matches: list) -> str:
        """
        Create a head-to-head summary document.
        
        Args:
            team_a: First team name
            team_b: Second team name
            matches: List of past meetings
            
        Returns:
            Formatted H2H summary
        """
        if not matches:
            return f"No head-to-head record found between {team_a} and {team_b}."
        
        # Count results
        team_a_wins = 0
        team_b_wins = 0
        draws = 0
        
        results_list = []
        
        for match in matches[:10]:  # Last 10 meetings
            home = match.get("homeTeam", {}).get("name", "")
            away = match.get("awayTeam", {}).get("name", "")
            score = match.get("score", {}).get("fullTime", {})
            home_score = score.get("home", 0)
            away_score = score.get("away", 0)
            
            if home_score > away_score:
                winner = home
            elif away_score > home_score:
                winner = away
            else:
                winner = None
            
            if winner == team_a or (home == team_a and home_score > away_score) or (away == team_a and away_score > home_score):
                team_a_wins += 1
            elif winner == team_b or (home == team_b and home_score > away_score) or (away == team_b and away_score > home_score):
                team_b_wins += 1
            else:
                draws += 1
            
            # Format result
            date = match.get("utcDate", "")[:10]
            results_list.append(f"{home} {home_score}-{away_score} {away}")
        
        recent_str = "; ".join(results_list[:5])
        
        document = (
            f"Head-to-head: {team_a} vs {team_b}. "
            f"From last {len(matches)} meetings: "
            f"{team_a} wins: {team_a_wins}, {team_b} wins: {team_b_wins}, Draws: {draws}. "
            f"Recent meetings: {recent_str}."
        )
        
        return document
    
    def format_h2h_metadata(self, team_a: str, team_b: str, team_a_id: int, team_b_id: int, matches: list) -> dict:
        """
        Extract H2H metadata.
        
        Args:
            team_a: First team name
            team_b: Second team name
            team_a_id: First team ID
            team_b_id: Second team ID
            matches: List of past meetings
            
        Returns:
            Metadata dictionary
        """
        return {
            "team_a": team_a,
            "team_b": team_b,
            "team_a_id": team_a_id,
            "team_b_id": team_b_id,
            "total_matches": len(matches),
        }
    
    # -------------------------------------------------------------------------
    # Ingestion Methods
    # -------------------------------------------------------------------------
    
    def ingest_matches(self, competition: str, season: Optional[int] = None) -> int:
        """
        Ingest all finished matches for a competition.
        
        Args:
            competition: Competition code (e.g., "PL")
            season: Season year (e.g., 2024)
            
        Returns:
            Number of matches ingested
        """
        print(f"Fetching matches for {competition}...")
        matches = self.api.get_finished_matches(competition, season)
        
        if not matches:
            print("  No matches found.")
            return 0
        
        print(f"  Found {len(matches)} matches. Processing...")
        
        ids = []
        documents = []
        metadatas = []
        
        for match in matches:
            match_id = f"{competition}_{match.get('id', 0)}"
            document = self.format_match_document(match)
            metadata = self.format_match_metadata(match)
            
            ids.append(match_id)
            documents.append(document)
            metadatas.append(metadata)
        
        # Batch insert
        self.store.add_matches_batch(ids, documents, metadatas)
        
        print(f"  ✓ Ingested {len(matches)} matches")
        return len(matches)
    
    def ingest_team_profiles(self, competition: str) -> int:
        """
        Ingest current team profiles from standings.
        
        Args:
            competition: Competition code (e.g., "PL")
            
        Returns:
            Number of teams ingested
        """
        print(f"Fetching team profiles for {competition}...")
        
        # Get standings
        standings = self.api.get_standings(competition)
        if not standings:
            print("  No standings found.")
            return 0
        
        # Get main table (TOTAL)
        table = standings[0].get("table", [])
        
        # Get teams
        teams = self.api.get_teams(competition)
        teams_by_id = {t["id"]: t for t in teams}
        
        count = 0
        for entry in table:
            team_id = entry.get("team", {}).get("id")
            team = teams_by_id.get(team_id, entry.get("team", {}))
            
            # Get recent matches for form
            try:
                recent = self.api.get_team_matches(team_id, status="FINISHED", limit=10)
            except Exception:
                recent = []
            
            document = self.format_team_document(team, entry, recent)
            metadata = self.format_team_metadata(team, entry)
            
            self.store.add_team_profile(
                team_id=f"{competition}_{team_id}",
                document=document,
                metadata=metadata,
            )
            count += 1
        
        print(f"  ✓ Ingested {count} team profiles")
        return count
    
    def ingest_head_to_head(self, competition: str) -> int:
        """
        Ingest H2H records for upcoming matches.
        
        Args:
            competition: Competition code
            
        Returns:
            Number of H2H records ingested
        """
        print(f"Fetching H2H data for upcoming {competition} matches...")
        
        # Get upcoming matches
        upcoming = self.api.get_upcoming_matches(competition, days_ahead=14)
        
        if not upcoming:
            print("  No upcoming matches found.")
            return 0
        
        count = 0
        for match in upcoming:
            match_id = match.get("id")
            home_team = match.get("homeTeam", {})
            away_team = match.get("awayTeam", {})
            
            try:
                h2h_data = self.api.get_head_to_head(match_id, limit=10)
                h2h_matches = h2h_data.get("matches", [])
            except Exception:
                h2h_matches = []
            
            if h2h_matches:
                document = self.format_h2h_document(
                    home_team.get("name", ""),
                    away_team.get("name", ""),
                    h2h_matches,
                )
                metadata = self.format_h2h_metadata(
                    home_team.get("name", ""),
                    away_team.get("name", ""),
                    home_team.get("id", 0),
                    away_team.get("id", 0),
                    h2h_matches,
                )
                
                # Create consistent ID regardless of order
                ids = sorted([home_team.get("id", 0), away_team.get("id", 0)])
                h2h_id = f"h2h_{ids[0]}_{ids[1]}"
                
                self.store.add_head_to_head(h2h_id, document, metadata)
                count += 1
        
        print(f"  ✓ Ingested {count} H2H records")
        return count
    def ingest_upcoming_matches(self, competition: str, days_ahead: int = 14) -> int:
        """
        Ingest upcoming match fixtures for display in UI.
        
        Args:
            competition: Competition code (e.g., "PL", "CL")
            days_ahead: Number of days to look ahead
            
        Returns:
            Number of fixtures ingested
        """
        print(f"Fetching upcoming matches for {competition}...")
        
        upcoming = self.api.get_upcoming_matches(competition, days_ahead=days_ahead)
        
        if not upcoming:
            print("  No upcoming matches found.")
            return 0
        
        print(f"  Found {len(upcoming)} upcoming matches. Processing...")
        
        ids = []
        documents = []
        metadatas = []
        
        for match in upcoming:
            match_id = f"{competition}_upcoming_{match.get('id', 0)}"
            document = self.format_upcoming_match_document(match)
            metadata = self.format_upcoming_match_metadata(match)
            
            ids.append(match_id)
            documents.append(document)
            metadatas.append(metadata)
        
        # Batch insert
        self.store.add_upcoming_matches_batch(ids, documents, metadatas)
        
        print(f"  ✓ Ingested {len(upcoming)} upcoming matches")
        return len(upcoming)
    def ingest_all(self, competition: str, season: Optional[int] = None, include_upcoming: bool = True) -> dict:
        """
        Run full ingestion for a competition.
        
        Args:
            competition: Competition code
            season: Season year
            include_upcoming: Whether to ingest upcoming fixtures
            
        Returns:
            Summary of ingested counts
        """
        print(f"\n{'='*50}")
        print(f" Ingesting data for {competition}")
        print(f"{'='*50}\n")
        
        results = {
            "matches": self.ingest_matches(competition, season),
            "teams": self.ingest_team_profiles(competition),
            "h2h": self.ingest_head_to_head(competition),
        }
        
        if include_upcoming:
            results["upcoming"] = self.ingest_upcoming_matches(competition)
        
        print(f"\n{'='*50}")
        print(f" Ingestion Complete")
        print(f"{'='*50}")
        print(f"  Matches: {results['matches']}")
        print(f"  Teams: {results['teams']}")
        print(f"  H2H: {results['h2h']}")
        if include_upcoming:
            print(f"  Upcoming: {results.get('upcoming', 0)}")
        
        return results



