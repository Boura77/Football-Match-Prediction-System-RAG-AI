"""
Retrieval Module

Functions to retrieve relevant context for match predictions.
Uses metadata filtering for accurate results.
"""

from typing import Optional
from src.rag.vector_store import VectorStore


class Retriever:
    """
    Retrieves relevant context from the vector store for predictions.
    Uses metadata filtering to ensure accurate results.
    """
    def __init__(self, vector_store: Optional[VectorStore] = None):
        """
        Initialize the retriever.
    
        Args:
        vector_store: VectorStore instance (creates new if not provided)
        """
        self.store = vector_store or VectorStore()
    
    def get_team_recent_matches(
        self,
        team_name: str,
        n_results: int = 5,
    ) -> list[str]:
        """
    Get recent matches for a team.         
    Args:
        team_name: Name of the team (or partial name like "Arsenal")
        n_results: Number of matches to retrieve
        
    Returns:
        List of match descriptions, sorted by date (newest first)
        """
    # Get all matches
        all_matches = self.store.matches.get(
            include=["documents", "metadatas"]
            )
    
        if not all_matches or not all_matches.get("documents"):
            return []
    
    # Filter matches where team played (home or away)
        team_matches = []
        for doc, meta in zip(all_matches["documents"], all_matches["metadatas"]):
            home = meta.get("home_team", "")
            away = meta.get("away_team", "")
            date = meta.get("date", "")
        
        # Check if team name matches (partial match)
        if team_name.lower() in home.lower() or team_name.lower() in away.lower():
            team_matches.append((date, doc))
    
    # Sort by date (newest first)
        team_matches.sort(key=lambda x: x[0], reverse=True)
    
    # Return just the documents
        return [doc for date, doc in team_matches[:n_results]]


    
    def get_team_profile(self, team_name: str) -> Optional[str]:
        """
        Get the current profile for a team.
        
        Args:
            team_name: Name of the team
            
        Returns:
            Team profile description or None
        """
        # Use metadata filter for exact team match
        results = self.store.teams.get(
            where={"team_name": {"$eq": team_name}},
            include=["documents"],
        )
        
        if results and results.get("documents"):
            return results["documents"][0]
        
        # Fallback to semantic search
        results = self.store.query_teams(
            query=team_name,
            n_results=1,
        )
        
        documents = results.get("documents", [[]])[0]
        return documents[0] if documents else None
    
    def get_head_to_head(self, team_a: str, team_b: str) -> Optional[str]:
        """
        Get head-to-head record between two teams.
        
        Args:
            team_a: First team name
            team_b: Second team name
            
        Returns:
            H2H description or None
        """
        # Try to find H2H with both team name combinations
        # First try: team_a vs team_b
        results = self.store.h2h.get(
            where={
                "$and": [
                    {"team_a": {"$eq": team_a}},
                    {"team_b": {"$eq": team_b}}
                ]
            },
            include=["documents"],
        )
        
        if results and results.get("documents"):
            return results["documents"][0]
        
        # Second try: team_b vs team_a (order might be different)
        results = self.store.h2h.get(
            where={
                "$and": [
                    {"team_a": {"$eq": team_b}},
                    {"team_b": {"$eq": team_a}}
                ]
            },
            include=["documents"],
        )
        
        if results and results.get("documents"):
            return results["documents"][0]
        
        # Fallback to semantic search
        results = self.store.query_h2h(
            query=f"{team_a} vs {team_b}",
            n_results=1,
        )
        
        documents = results.get("documents", [[]])[0]
        if documents:
            # Verify the result actually contains both teams
            doc = documents[0]
            if team_a.lower() in doc.lower() and team_b.lower() in doc.lower():
                return doc
        
        return None
    
    def get_match_context(
        self,
        home_team: str,
        away_team: str,
        n_recent_matches: int = 5,
    ) -> dict:
        """
        Get all relevant context for a match prediction.
        
        This is the main method to call before making a prediction.
        
        Args:
            home_team: Home team name
            away_team: Away team name
            n_recent_matches: Number of recent matches per team
            
        Returns:
            Dictionary containing all context:
            {
                "home_team_profile": str,
                "away_team_profile": str,
                "home_team_recent": list[str],
                "away_team_recent": list[str],
                "head_to_head": str,
            }
        """
        context = {
            "home_team_profile": self.get_team_profile(home_team),
            "away_team_profile": self.get_team_profile(away_team),
            "home_team_recent": self.get_team_recent_matches(home_team, n_recent_matches),
            "away_team_recent": self.get_team_recent_matches(away_team, n_recent_matches),
            "head_to_head": self.get_head_to_head(home_team, away_team),
        }
        
        return context
    
    def format_context_for_prompt(
        self,
        home_team: str,
        away_team: str,
        n_recent_matches: int = 5,
    ) -> str:
        """
        Get context formatted as a string ready for the LLM prompt.
        
        Args:
            home_team: Home team name
            away_team: Away team name
            n_recent_matches: Number of recent matches per team
            
        Returns:
            Formatted context string
        """
        context = self.get_match_context(home_team, away_team, n_recent_matches)
        
        sections = []
        
        # Home team profile
        if context["home_team_profile"]:
            sections.append(f"HOME TEAM ({home_team}):\n{context['home_team_profile']}")
        
        # Away team profile
        if context["away_team_profile"]:
            sections.append(f"AWAY TEAM ({away_team}):\n{context['away_team_profile']}")
        
        # Home team recent matches
        if context["home_team_recent"]:
            recent = "\n".join(f"  - {m}" for m in context["home_team_recent"])
            sections.append(f"{home_team} RECENT MATCHES:\n{recent}")
        
        # Away team recent matches
        if context["away_team_recent"]:
            recent = "\n".join(f"  - {m}" for m in context["away_team_recent"])
            sections.append(f"{away_team} RECENT MATCHES:\n{recent}")
        
        # Head to head
        if context["head_to_head"]:
            sections.append(f"HEAD-TO-HEAD:\n{context['head_to_head']}")
        else:
            sections.append(f"HEAD-TO-HEAD:\nNo head-to-head record found for {home_team} vs {away_team}.")
        
        if not sections:
            return "No historical context available for this match."
        
        return "\n\n".join(sections)


def get_retriever() -> Retriever:
    """Get a configured Retriever instance."""
    return Retriever()


if __name__ == "__main__":
    # Quick test
    retriever = Retriever()
    
    # Test retrieval (will only work after ingestion)
    context = retriever.format_context_for_prompt("Arsenal", "Chelsea")
    print("Context for Arsenal vs Chelsea:")
    print("-" * 50)
    print(context)