"""
Vector Store Module

Basic ChromaDB setup for storing and retrieving football match data.
"""

import chromadb
from chromadb.utils import embedding_functions
from typing import Optional
from pathlib import Path

from src.config import get_config


class VectorStore:
    """
    Simple wrapper around ChromaDB for football data.
    
    Collections:
        - match_history: Historical match results
        - team_profiles: Current team information
        - head_to_head: H2H records between teams
    """
    
    def __init__(self, persist_dir: Optional[Path] = None):
        """
        Initialize the vector store.
        
        Args:
            persist_dir: Directory to store ChromaDB data. 
                        Uses config default if not provided.
        """
        cfg = get_config()
        self.persist_dir = persist_dir or cfg.chroma.persist_dir
        
        # Ensure directory exists
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))
        
        # Use sentence-transformers for embeddings
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Initialize collections
        self._init_collections()
    
    def _init_collections(self) -> None:
        """Create or get the required collections."""
        
        # Match history collection
        self.matches = self.client.get_or_create_collection(
            name="match_history",
            embedding_function=self.embedding_fn,
            metadata={"description": "Historical match results"}
        )
        
        # Team profiles collection
        self.teams = self.client.get_or_create_collection(
            name="team_profiles",
            embedding_function=self.embedding_fn,
            metadata={"description": "Current team information"}
        )
        
        # Head-to-head collection
        self.h2h = self.client.get_or_create_collection(
            name="head_to_head",
            embedding_function=self.embedding_fn,
            metadata={"description": "Head-to-head records"}
        )

        self.upcoming = self.client.get_or_create_collection(
        name="upcoming_matches",
        embedding_function=self.embedding_fn,
        metadata={"description": "Upcoming match fixtures"}
        )
    
    # -------------------------------------------------------------------------
    # Add Documents
    # -------------------------------------------------------------------------
    
    def add_match(
        self,
        match_id: str,
        document: str,
        metadata: dict,
    ) -> None:
        """
        Add a single match to the collection.
        
        Args:
            match_id: Unique identifier for the match
            document: Text description of the match
            metadata: Additional data (teams, date, score, etc.)
        """
        self.matches.upsert(
            ids=[match_id],
            documents=[document],
            metadatas=[metadata],
        )
    
    def add_matches_batch(
        self,
        match_ids: list[str],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        """
        Add multiple matches at once.
        
        Args:
            match_ids: List of unique identifiers
            documents: List of text descriptions
            metadatas: List of metadata dicts
        """
        self.matches.upsert(
            ids=match_ids,
            documents=documents,
            metadatas=metadatas,
        )
    
    def add_team_profile(
        self,
        team_id: str,
        document: str,
        metadata: dict,
    ) -> None:
        """
        Add or update a team profile.
        
        Args:
            team_id: Unique identifier for the team
            document: Text description of team's current state
            metadata: Additional data (position, form, etc.)
        """
        self.teams.upsert(
            ids=[team_id],
            documents=[document],
            metadatas=[metadata],
        )
    
    def add_head_to_head(
        self,
        h2h_id: str,
        document: str,
        metadata: dict,
    ) -> None:
        """
        Add or update a head-to-head record.
        
        Args:
            h2h_id: Unique identifier (e.g., "team1_vs_team2")
            document: Text description of H2H history
            metadata: Additional data (wins, draws, etc.)
        """
        self.h2h.upsert(
            ids=[h2h_id],
            documents=[document],
            metadatas=[metadata],
        )
    
    # -------------------------------------------------------------------------
    # Query Documents
    # -------------------------------------------------------------------------
    
    def query_matches(
        self,
        query: str,
        n_results: int = 10,
        where: Optional[dict] = None,
    ) -> dict:
        """
        Search for relevant matches.
        
        Args:
            query: Search query text
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Query results with documents, metadatas, and distances
        """
        return self.matches.query(
            query_texts=[query],
            n_results=n_results,
            where=where,
        )
    
    def query_teams(
        self,
        query: str,
        n_results: int = 5,
    ) -> dict:
        """
        Search for team profiles.
        
        Args:
            query: Search query (usually team name)
            n_results: Number of results to return
            
        Returns:
            Query results
        """
        return self.teams.query(
            query_texts=[query],
            n_results=n_results,
        )
    
    def query_h2h(
        self,
        query: str,
        n_results: int = 3,
    ) -> dict:
        """
        Search for head-to-head records.
        
        Args:
            query: Search query (usually "team1 vs team2")
            n_results: Number of results to return
            
        Returns:
            Query results
        """
        return self.h2h.query(
            query_texts=[query],
            n_results=n_results,
        )
    
    def add_upcoming_match(
        self,
        match_id: str,
        document: str,
        metadata: dict,
        
    ) -> None:
        """
        Add an upcoming match fixture.
        
        Args:
            match_id: Unique match identifier
            document: Match description
            metadata: Match metadata (competition, teams, date, etc.)
        """
        self.upcoming.upsert(
            ids=[match_id],
            documents=[document],
            metadatas=[metadata],
        )
    
    def add_upcoming_matches_batch(
        self,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        """Batch add upcoming matches."""
        if not ids:
            return
        self.upcoming.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )
    
    def get_upcoming_matches(
        self,
        competition: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """
        Get upcoming matches from the store.
        
        Args:
            competition: Filter by competition code (e.g., "PL", "CL")
            limit: Maximum number of matches to return
            
        Returns:
            List of match dictionaries with metadata
        """
        where_filter = {"competition": competition} if competition else None
        
        results = self.upcoming.get(
            where=where_filter,
            limit=limit,
            include=["documents", "metadatas"]
        )
        
        matches = []
        if results and results.get("documents"):
            for doc, meta in zip(results["documents"], results["metadatas"]):
                matches.append({
                    "id": meta.get("match_id"),
                    "home_team": meta.get("home_team"),
                    "away_team": meta.get("away_team"),
                    "date": meta.get("date"),
                    "time": meta.get("time"),
                    "competition": meta.get("competition"),
                    "venue": meta.get("venue"),
                    "document": doc,
                })
        
        # Sort by date
        matches.sort(key=lambda x: x.get("date", ""))
        return matches
    
    # -------------------------------------------------------------------------
    # Utility Methods
    # -------------------------------------------------------------------------
    
    def get_collection_stats(self) -> dict:
        """Get counts for all collections."""
        return {
            "matches": self.matches.count(),
            "teams": self.teams.count(),
            "h2h": self.h2h.count(),
            "upcoming": self.upcoming.count()
        }
    
    def clear_all(self) -> None:
        """Delete all data from all collections. Use with caution!"""
        self.client.delete_collection("match_history")
        self.client.delete_collection("team_profiles")
        self.client.delete_collection("head_to_head")
        self.client.delete_collection("upcoming_matches")
        self._init_collections()


# Convenience function
def get_vector_store() -> VectorStore:
    """Get a configured VectorStore instance."""
    return VectorStore()


if __name__ == "__main__":
    # Quick test
    store = VectorStore()
    print("✓ VectorStore initialized")
    print(f"  Collections: {store.get_collection_stats()}")
