"""
Prompt templates for match prediction.

Each prompt is designed for a specific step in the prediction pipeline.
"""

# Step 1: Summarize the RAG context
CONTEXT_SUMMARY_PROMPT = """You are a football analyst preparing context for a match prediction.

Retrieved Information:
{rag_context}

Summarize the key factors for the upcoming match between {home_team} and {away_team}. Focus on:
1. Recent form of both teams (last 5 matches)
2. League position and points
3. Goals scored and conceded
4. Home/away performance

Keep your summary factual and concise. Do not make predictions yet.
"""

# Step 2: Analyze the matchup
MATCHUP_ANALYSIS_PROMPT = """You are an expert football analyst evaluating an upcoming match.

Match: {home_team} vs {away_team}
Competition: {competition}
Date: {match_date}

Context Summary:
{context_summary}

Analyze this matchup by evaluating:

1. FORM COMPARISON
   - Which team is in better form?
   - Any winning/losing streaks?

2. HOME ADVANTAGE
   - How strong is {home_team} at home?
   - How does {away_team} perform away?

3. GOALS ANALYSIS
   - Which team scores more?
   - Which team concedes more?

4. KEY FACTORS
   - What advantages does {home_team} have?
   - What advantages does {away_team} have?

Provide objective analysis. Do not give final prediction yet.
"""

# Step 3: Generate prediction with probabilities
PREDICTION_PROMPT = """You are a football prediction model. Based on the analysis, generate match outcome probabilities.

Match: {home_team} vs {away_team}
Competition: {competition}

Matchup Analysis:
{matchup_analysis}

Generate your prediction in EXACTLY this format. Output each section ONLY ONCE:

PROBABILITIES:
- {home_team} Win: X%
- Draw: X%
- {away_team} Win: X%

PREDICTED OUTCOME: Home Win / Draw / Away Win

CONFIDENCE: High / Medium / Low

KEY REASONS:
1. [Reason explaining the prediction based on form, goals, or home advantage - max 40 words]
2. [Second distinct reason from the analysis - max 40 words]
3. [Third distinct reason from the analysis - max 40 words]

RISK FACTORS:
1. [First factor that could upset this prediction - max 40 words]
2. [Second risk factor - max 40 words]
3. [Third risk factor - max 40 words]

IMPORTANT: Do not repeat any section. Do not include the analysis again. Only output the prediction format above.
"""

# Step 4: Evaluate prediction confidence
CONFIDENCE_CHECK_PROMPT = """Review this match prediction for accuracy.

Prediction:
{prediction}

Evaluate:

1. EVIDENCE STRENGTH (1-10): How well does data support this prediction?

2. UNCERTAINTY LEVEL (1-10): How many unknowns could affect the outcome?

3. SUGGESTED ADJUSTMENT: Should confidence be higher or lower? Why?

4. FINAL CONFIDENCE: [High / Medium / Low]

5. RELIABILITY SCORE: [1-10]
"""


def get_context_summary_prompt(rag_context: str, home_team: str, away_team: str) -> str:
    """Format the context summary prompt."""
    return CONTEXT_SUMMARY_PROMPT.format(
        rag_context=rag_context,
        home_team=home_team,
        away_team=away_team,
    )


def get_matchup_analysis_prompt(
    home_team: str,
    away_team: str,
    competition: str,
    match_date: str,
    context_summary: str,
) -> str:
    """Format the matchup analysis prompt."""
    return MATCHUP_ANALYSIS_PROMPT.format(
        home_team=home_team,
        away_team=away_team,
        competition=competition,
        match_date=match_date,
        context_summary=context_summary,
    )


def get_prediction_prompt(
    home_team: str,
    away_team: str,
    competition: str,
    matchup_analysis: str,
) -> str:
    """Format the prediction prompt."""
    return PREDICTION_PROMPT.format(
        home_team=home_team,
        away_team=away_team,
        competition=competition,
        matchup_analysis=matchup_analysis,
    )


def get_confidence_check_prompt(prediction: str) -> str:
    """Format the confidence check prompt."""
    return CONFIDENCE_CHECK_PROMPT.format(prediction=prediction)