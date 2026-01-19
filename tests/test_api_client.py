"""
Tests for the Football-Data.org API client.
"""

import pytest
from unittest.mock import Mock, patch

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.api_client import FootballDataClient, RateLimiter


class TestRateLimiter:
    """Tests for the RateLimiter class."""
    
    def test_init_default(self):
        limiter = RateLimiter()
        assert limiter.requests_per_minute == 10
        assert limiter.min_interval == 6.0
    
    def test_init_custom(self):
        limiter = RateLimiter(requests_per_minute=30)
        assert limiter.requests_per_minute == 30
        assert limiter.min_interval == 2.0


class TestFootballDataClient:
    """Tests for the FootballDataClient class."""
    
    def test_init_without_key_raises(self):
        """Should raise ValueError if no API key provided."""
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(ValueError, match="API key not provided"):
                FootballDataClient(api_key="")
    
    def test_init_with_key(self):
        """Should initialize successfully with API key."""
        client = FootballDataClient(api_key="test_key")
        assert client.api_key == "test_key"
    
    def test_headers(self):
        """Should include auth token in headers."""
        client = FootballDataClient(api_key="test_key")
        assert client.headers == {"X-Auth-Token": "test_key"}


class TestHelperFunctions:
    """Tests for helper functions."""
    
    def test_parse_match_result_home_win(self):
        from src.utils.helpers import parse_match_result
        assert parse_match_result(3, 1) == "home"
    
    def test_parse_match_result_away_win(self):
        from src.utils.helpers import parse_match_result
        assert parse_match_result(0, 2) == "away"
    
    def test_parse_match_result_draw(self):
        from src.utils.helpers import parse_match_result
        assert parse_match_result(1, 1) == "draw"
    
    def test_calculate_form_string(self):
        from src.utils.helpers import calculate_form_string
        results = ["W", "W", "D", "L", "W", "L", "L"]
        assert calculate_form_string(results, 5) == "WWDLW"
    
    def test_calculate_points_from_form(self):
        from src.utils.helpers import calculate_points_from_form
        assert calculate_points_from_form("WWDLW") == 10  # 3+3+1+0+3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
