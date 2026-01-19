"""
Helper utilities for the Football Prediction Engine.
"""

import logging
import sys
from datetime import datetime
from typing import Literal, Optional

from src.config import get_config


def setup_logging(
    level: Optional[str] = None,
    format_string: Optional[str] = None,
) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR)
        format_string: Custom format string
        
    Returns:
        Configured logger instance
    """
    cfg = get_config()
    log_level = level or cfg.log_level
    
    if format_string is None:
        format_string = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=format_string,
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    
    return logging.getLogger("football_prediction")


def format_date(date_input: datetime | str, output_format: str = "%Y-%m-%d") -> str:
    """
    Format a date to a string.
    
    Args:
        date_input: DateTime object or ISO string
        output_format: Desired output format
        
    Returns:
        Formatted date string
    """
    if isinstance(date_input, str):
        # Parse ISO format
        date_input = datetime.fromisoformat(date_input.replace("Z", "+00:00"))
    
    return date_input.strftime(output_format)


def parse_match_result(
    home_score: int,
    away_score: int,
) -> Literal["home", "draw", "away"]:
    """
    Determine match result from scores.
    
    Args:
        home_score: Goals scored by home team
        away_score: Goals scored by away team
        
    Returns:
        Result category: "home", "draw", or "away"
    """
    if home_score > away_score:
        return "home"
    elif away_score > home_score:
        return "away"
    else:
        return "draw"


def calculate_form_string(
    results: list[Literal["W", "D", "L"]],
    last_n: int = 5,
) -> str:
    """
    Create a form string from recent results.
    
    Args:
        results: List of results (W/D/L), most recent first
        last_n: Number of results to include
        
    Returns:
        Form string like "WWDLW"
    """
    return "".join(results[:last_n])


def calculate_points_from_form(form: str) -> int:
    """
    Calculate points from a form string.
    
    Args:
        form: Form string like "WWDLW"
        
    Returns:
        Total points (W=3, D=1, L=0)
    """
    points_map = {"W": 3, "D": 1, "L": 0}
    return sum(points_map.get(r, 0) for r in form)


def extract_team_form(
    matches: list[dict],
    team_id: int,
    last_n: int = 5,
) -> list[Literal["W", "D", "L"]]:
    """
    Extract form (W/D/L) for a team from match history.
    
    Args:
        matches: List of match objects from API
        team_id: The team to analyze
        last_n: Number of matches to analyze
        
    Returns:
        List of results from the team's perspective
    """
    form = []
    
    for match in matches[:last_n]:
        if match.get("status") != "FINISHED":
            continue
        
        home_team_id = match.get("homeTeam", {}).get("id")
        away_team_id = match.get("awayTeam", {}).get("id")
        
        score = match.get("score", {}).get("fullTime", {})
        home_score = score.get("home")
        away_score = score.get("away")
        
        if home_score is None or away_score is None:
            continue
        
        if team_id == home_team_id:
            if home_score > away_score:
                form.append("W")
            elif home_score < away_score:
                form.append("L")
            else:
                form.append("D")
        elif team_id == away_team_id:
            if away_score > home_score:
                form.append("W")
            elif away_score < home_score:
                form.append("L")
            else:
                form.append("D")
    
    return form


def format_match_for_display(match: dict) -> str:
    """
    Format a match object for human-readable display.
    
    Args:
        match: Match object from API
        
    Returns:
        Formatted string
    """
    home = match.get("homeTeam", {}).get("shortName", "Home")
    away = match.get("awayTeam", {}).get("shortName", "Away")
    date = match.get("utcDate", "")
    status = match.get("status", "")
    
    if date:
        date = format_date(date, "%d %b %Y %H:%M")
    
    if status == "FINISHED":
        score = match.get("score", {}).get("fullTime", {})
        home_score = score.get("home", 0)
        away_score = score.get("away", 0)
        return f"{home} {home_score}-{away_score} {away}"
    else:
        return f"{home} vs {away} ({date})"


def competition_name(code: str) -> str:
    """
    Get human-readable competition name from code.
    
    Args:
        code: Competition code (PL, CL, etc.)
        
    Returns:
        Full competition name
    """
    names = {
        "PL": "Premier League",
        "CL": "UEFA Champions League",
        "EL": "UEFA Europa League",
        "FL1": "Ligue 1",
        "BL1": "Bundesliga",
        "SA": "Serie A",
        "PD": "La Liga",
    }
    return names.get(code, code)
