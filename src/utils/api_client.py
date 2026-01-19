"""
API client for Football-Data.org.

Handles authentication, rate limiting, and request management.
"""

import time
from datetime import datetime, timedelta
from typing import Any, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import get_config


class RateLimiter:
    """Simple rate limiter for API requests."""
    
    def __init__(self, requests_per_minute: int = 10):
        self.requests_per_minute = requests_per_minute
        self.min_interval = 60.0 / requests_per_minute
        self.last_request_time: Optional[float] = None
    
    def wait_if_needed(self) -> None:
        """Wait if necessary to respect rate limits."""
        if self.last_request_time is not None:
            elapsed = time.time() - self.last_request_time
            if elapsed < self.min_interval:
                time.sleep(self.min_interval - elapsed)
        self.last_request_time = time.time()


class FootballDataClient:
    """
    Client for the Football-Data.org API.
    
    Provides methods to fetch matches, standings, teams, and other data
    for Premier League and Champions League.
    """
    
    # Competition codes
    PREMIER_LEAGUE = "PL"
    CHAMPIONS_LEAGUE = "CL"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the client.
        
        Args:
            api_key: Football-Data.org API key. If not provided, loads from config.
        """
        cfg = get_config()
        self.api_key = api_key or cfg.football_data.api_key
        self.base_url = cfg.football_data.base_url
        self.rate_limiter = RateLimiter(cfg.football_data.requests_per_minute)
        
        if not self.api_key:
            raise ValueError(
                "Football-Data.org API key not provided. "
                "Set FOOTBALL_DATA_API_KEY environment variable."
            )
    
    @property
    def headers(self) -> dict[str, str]:
        """Request headers with authentication."""
        return {"X-Auth-Token": self.api_key}
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def _request(self, endpoint: str, params: Optional[dict] = None) -> dict[str, Any]:
        """
        Make an API request with rate limiting and retry logic.
        
        Args:
            endpoint: API endpoint (e.g., "/competitions/PL/matches")
            params: Optional query parameters
            
        Returns:
            JSON response as dictionary
        """
        self.rate_limiter.wait_if_needed()
        
        url = f"{self.base_url}{endpoint}"
        
        with httpx.Client() as client:
            response = client.get(url, headers=self.headers, params=params, timeout=30.0)
            response.raise_for_status()
            return response.json()
    
    # -------------------------------------------------------------------------
    # Competition Endpoints
    # -------------------------------------------------------------------------
    
    def get_competitions(self) -> list[dict]:
        """Get list of available competitions."""
        data = self._request("/competitions")
        return data.get("competitions", [])
    
    def get_competition(self, competition_code: str) -> dict:
        """
        Get details for a specific competition.
        
        Args:
            competition_code: Competition code (e.g., "PL", "CL")
        """
        return self._request(f"/competitions/{competition_code}")
    
    # -------------------------------------------------------------------------
    # Match Endpoints
    # -------------------------------------------------------------------------
    
    def get_matches(
        self,
        competition_code: str,
        season: Optional[int] = None,
        matchday: Optional[int] = None,
        status: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> list[dict]:
        """
        Get matches for a competition.
        
        Args:
            competition_code: Competition code (e.g., "PL", "CL")
            season: Season year (e.g., 2024 for 2024/25 season)
            matchday: Specific matchday number
            status: Match status (SCHEDULED, LIVE, FINISHED, etc.)
            date_from: Start date (YYYY-MM-DD)
            date_to: End date (YYYY-MM-DD)
            
        Returns:
            List of match objects
        """
        params = {}
        if season:
            params["season"] = season
        if matchday:
            params["matchday"] = matchday
        if status:
            params["status"] = status
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to
        
        data = self._request(f"/competitions/{competition_code}/matches", params)
        return data.get("matches", [])
    
    def get_upcoming_matches(
        self,
        competition_code: str,
        days_ahead: int = 7,
    ) -> list[dict]:
        """
        Get upcoming matches for the next N days.
        
        Args:
            competition_code: Competition code
            days_ahead: Number of days to look ahead
            
        Returns:
            List of upcoming match objects
        """
        today = datetime.now().strftime("%Y-%m-%d")
        future = (datetime.now() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        
        return self.get_matches(
            competition_code,
            date_from=today,
            date_to=future,
            status="SCHEDULED",
        )
    
    def get_match(self, match_id: int) -> dict:
        """
        Get details for a specific match.
        
        Args:
            match_id: The match ID
            
        Returns:
            Match object with full details
        """
        return self._request(f"/matches/{match_id}")
    
    def get_finished_matches(
        self,
        competition_code: str,
        season: Optional[int] = None,
    ) -> list[dict]:
        """
        Get all finished matches for a competition/season.
        
        Args:
            competition_code: Competition code
            season: Season year (defaults to current season)
            
        Returns:
            List of finished match objects
        """
        return self.get_matches(competition_code, season=season, status="FINISHED")
    
    def get_head_to_head(self, match_id: int, limit: int = 10) -> dict:
        """
        Get head-to-head data for teams in a match.
        
        Args:
            match_id: The match ID
            limit: Maximum number of past meetings to return
            
        Returns:
            Head-to-head statistics and past meetings
        """
        params = {"limit": limit}
        return self._request(f"/matches/{match_id}/head2head", params)
    
    # -------------------------------------------------------------------------
    # Standings Endpoints
    # -------------------------------------------------------------------------
    
    def get_standings(
        self,
        competition_code: str,
        season: Optional[int] = None,
    ) -> list[dict]:
        """
        Get current standings for a competition.
        
        Args:
            competition_code: Competition code
            season: Season year
            
        Returns:
            Standings table
        """
        params = {}
        if season:
            params["season"] = season
        
        data = self._request(f"/competitions/{competition_code}/standings", params)
        return data.get("standings", [])
    
    # -------------------------------------------------------------------------
    # Team Endpoints
    # -------------------------------------------------------------------------
    
    def get_teams(self, competition_code: str, season: Optional[int] = None) -> list[dict]:
        """
        Get all teams in a competition.
        
        Args:
            competition_code: Competition code
            season: Season year
            
        Returns:
            List of team objects
        """
        params = {}
        if season:
            params["season"] = season
        
        data = self._request(f"/competitions/{competition_code}/teams", params)
        return data.get("teams", [])
    
    def get_team(self, team_id: int) -> dict:
        """
        Get details for a specific team.
        
        Args:
            team_id: The team ID
            
        Returns:
            Team object with full details
        """
        return self._request(f"/teams/{team_id}")
    
    def get_team_matches(
        self,
        team_id: int,
        status: Optional[str] = None,
        limit: int = 10,
    ) -> list[dict]:
        """
        Get recent matches for a team.
        
        Args:
            team_id: The team ID
            status: Match status filter
            limit: Maximum matches to return
            
        Returns:
            List of match objects
        """
        params = {"limit": limit}
        if status:
            params["status"] = status
        
        data = self._request(f"/teams/{team_id}/matches", params)
        return data.get("matches", [])
    
    # -------------------------------------------------------------------------
    # Scorers Endpoints
    # -------------------------------------------------------------------------
    
    def get_scorers(
        self,
        competition_code: str,
        season: Optional[int] = None,
        limit: int = 10,
    ) -> list[dict]:
        """
        Get top scorers for a competition.
        
        Args:
            competition_code: Competition code
            season: Season year
            limit: Number of scorers to return
            
        Returns:
            List of scorer objects
        """
        params = {"limit": limit}
        if season:
            params["season"] = season
        
        data = self._request(f"/competitions/{competition_code}/scorers", params)
        return data.get("scorers", [])


# Convenience functions
def get_client(api_key: Optional[str] = None) -> FootballDataClient:
    """Get a configured FootballDataClient instance."""
    return FootballDataClient(api_key)


if __name__ == "__main__":
    # Quick test
    try:
        client = FootballDataClient()
        print("✓ Client initialized successfully")
        
        # Test fetching competitions
        competitions = client.get_competitions()
        print(f"✓ Found {len(competitions)} competitions")
        
    except ValueError as e:
        print(f"✗ Configuration error: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")
