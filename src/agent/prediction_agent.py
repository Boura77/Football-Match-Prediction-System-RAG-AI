"""
Agentic Workflow for Match Prediction

The agent autonomously:
1. Plans what data to retrieve
2. Executes retrieval based on plan
3. Generates prediction
4. Self-evaluates and refines
"""

import anthropic
from typing import Dict, List, Optional
from src.config import get_config
from src.rag.retrieval import Retriever
from src.prompts.templates import (
    get_context_summary_prompt,
    get_matchup_analysis_prompt,
    get_prediction_prompt,
)


class PredictionAgent:
    """
    Autonomous agent that orchestrates the match prediction pipeline.
    """
    
    def __init__(self):
        """Initialize the agent with retriever and LLM client."""
        self.config = get_config()
        self.retriever = Retriever()
        self.client = anthropic.Anthropic(api_key=self.config.anthropic.api_key)
    
    def _call_claude(self, prompt: str, max_tokens: int = 1024) -> str:
        """
        Call Claude API with consistent settings.
        
        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens in response
            
        Returns:
            Claude's response text
        """
        message = self.client.messages.create(
            model=self.config.anthropic.model,
            max_tokens=max_tokens,
            temperature=0.3,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    
    def create_retrieval_plan(
        self,
        home_team: str,
        away_team: str,
    ) -> Dict[str, bool]:
        """
        Agent decides what information it needs to retrieve.
        
        Args:
            home_team: Home team name
            away_team: Away team name
            
        Returns:
            Dictionary indicating what data to retrieve
        """
        planning_prompt = f"""You are planning data retrieval for a match prediction: {home_team} vs {away_team}.

Available data sources:
1. Team profiles (current season stats, league position, form)
2. Recent matches (last 5 matches for each team)
3. Head-to-head history (past meetings between these teams)

For an accurate prediction, which data sources are ESSENTIAL?

Respond in this exact format:
team_profiles: yes/no
recent_matches: yes/no
head_to_head: yes/no

Explain your reasoning in one sentence after each.
"""
        
        response = self._call_claude(planning_prompt, max_tokens=256)
        
        # Parse response (simple parsing, could be improved)
        plan = {
            "team_profiles": "yes" in response.lower().split("team_profiles:")[1].split("\n")[0],
            "recent_matches": "yes" in response.lower().split("recent_matches:")[1].split("\n")[0],
            "head_to_head": "yes" in response.lower().split("head_to_head:")[1].split("\n")[0] if "head_to_head:" in response.lower() else True,
        }
        
        print(f"📋 Agent's Retrieval Plan:")
        print(f"   Team Profiles: {'✓' if plan['team_profiles'] else '✗'}")
        print(f"   Recent Matches: {'✓' if plan['recent_matches'] else '✗'}")
        print(f"   Head-to-Head: {'✓' if plan['head_to_head'] else '✗'}")
        
        return plan
    
    def execute_retrieval_plan(
        self,
        home_team: str,
        away_team: str,
        plan: Dict[str, bool],
    ) -> Dict[str, any]:
        """
        Execute the retrieval plan and gather data.
        
        Args:
            home_team: Home team name
            away_team: Away team name
            plan: Retrieval plan from create_retrieval_plan()
            
        Returns:
            Dictionary containing retrieved context
        """
        print("\n🔍 Executing Retrieval...")
        
        context = {}
        
        if plan.get("team_profiles", True):
            context["home_profile"] = self.retriever.get_team_profile(home_team)
            context["away_profile"] = self.retriever.get_team_profile(away_team)
            print(f"   ✓ Retrieved team profiles")
        
        if plan.get("recent_matches", True):
            context["home_recent"] = self.retriever.get_team_recent_matches(home_team, n_results=5)
            context["away_recent"] = self.retriever.get_team_recent_matches(away_team, n_results=5)
            print(f"   ✓ Retrieved recent matches")
        
        if plan.get("head_to_head", True):
            context["h2h"] = self.retriever.get_head_to_head(home_team, away_team)
            print(f"   ✓ Retrieved head-to-head data")
        
        return context
    
    def generate_prediction(
        self,
        home_team: str,
        away_team: str,
        context: Dict[str, any],
        competition: str = "Premier League",
    ) -> str:
        """
        Generate prediction using the 3-step prompt pipeline.
        
        Args:
            home_team: Home team name
            away_team: Away team name
            context: Retrieved context data
            competition: Competition name
            
        Returns:
            Final prediction text
        """
        print("\n🤖 Generating Prediction...")
        
        # Format context for prompt
        formatted_context = self._format_context(home_team, away_team, context)
        
        # Step 1: Summarize context
        print("   [1/3] Summarizing context...")
        summary_prompt = get_context_summary_prompt(formatted_context, home_team, away_team)
        context_summary = self._call_claude(summary_prompt)
        
        # Step 2: Analyze matchup
        print("   [2/3] Analyzing matchup...")
        analysis_prompt = get_matchup_analysis_prompt(
            home_team, away_team, competition, "Next Matchday", context_summary
        )
        matchup_analysis = self._call_claude(analysis_prompt, max_tokens=2048)
        
        # Step 3: Generate prediction
        print("   [3/3] Generating prediction...")
        prediction_prompt = get_prediction_prompt(
            home_team, away_team, competition, matchup_analysis
        )
        prediction = self._call_claude(prediction_prompt, max_tokens=1024)
        
        return prediction
    
    def evaluate_prediction(self, prediction: str) -> Dict[str, any]:
        """
        Agent evaluates its own prediction for quality and confidence.
        
        Args:
            prediction: The generated prediction text
            
        Returns:
            Evaluation results with confidence assessment
        """
        print("\n🔎 Self-Evaluating Prediction...")
        
        eval_prompt = f"""You are evaluating this match prediction for quality:

{prediction}

Evaluate on these criteria (score 1-10 for each):

1. EVIDENCE STRENGTH: How well is this prediction supported by data?
2. LOGIC QUALITY: Is the reasoning sound and consistent?
3. UNCERTAINTY HANDLING: Are risks and limitations acknowledged?
4. CONFIDENCE CALIBRATION: Is the stated confidence appropriate?

Respond in this format:
evidence_strength: [score]/10 - [brief reason]
logic_quality: [score]/10 - [brief reason]
uncertainty_handling: [score]/10 - [brief reason]
confidence_calibration: [score]/10 - [brief reason]

overall_quality: [score]/10
recommendation: [ACCEPT/REFINE/REJECT]
"""
        
        evaluation = self._call_claude(eval_prompt, max_tokens=512)
        
        # Simple parsing
        overall_score = 7  # default
        try:
            if "overall_quality:" in evaluation:
                score_text = evaluation.split("overall_quality:")[1].split("/")[0].strip()
                overall_score = int(score_text)
        except:
            pass
        
        recommendation = "ACCEPT"
        if "REFINE" in evaluation.upper():
            recommendation = "REFINE"
        elif "REJECT" in evaluation.upper():
            recommendation = "REJECT"
        
        print(f"   Overall Quality: {overall_score}/10")
        print(f"   Recommendation: {recommendation}")
        
        return {
            "overall_score": overall_score,
            "recommendation": recommendation,
            "full_evaluation": evaluation,
        }
    
    def refine_prediction(
        self,
        original_prediction: str,
        evaluation: Dict[str, any],
    ) -> str:
        """
        Refine prediction based on evaluation feedback.
        
        Args:
            original_prediction: Original prediction text
            evaluation: Evaluation results
            
        Returns:
            Refined prediction
        """
        print("\n🔧 Refining Prediction...")
        
        refine_prompt = f"""Your original prediction:
{original_prediction}

Evaluation feedback:
{evaluation['full_evaluation']}

Refine your prediction to address the concerns raised. Keep the same format but improve:
- Strengthen weak reasoning
- Better acknowledge uncertainties
- Adjust confidence if needed

Output the COMPLETE refined prediction in the same format as the original.
"""
        
        refined = self._call_claude(refine_prompt, max_tokens=1024)
        print("   ✓ Prediction refined")
        
        return refined
    
    def predict(
        self,
        home_team: str,
        away_team: str,
        competition: str = "Premier League",
        auto_refine: bool = True,
    ) -> Dict[str, any]:
        """
        Full agentic workflow: Plan → Retrieve → Predict → Evaluate → Refine
        
        Args:
            home_team: Home team name
            away_team: Away team name
            competition: Competition name
            auto_refine: Whether to automatically refine low-quality predictions
            
        Returns:
            Dictionary with prediction and metadata
        """
        print("\n" + "="*60)
        print(f" 🤖 AGENT PREDICTION: {home_team} vs {away_team}")
        print("="*60)
        
        # Step 1: Plan
        plan = self.create_retrieval_plan(home_team, away_team)
        
        # Step 2: Retrieve
        context = self.execute_retrieval_plan(home_team, away_team, plan)
        
        # Step 3: Predict
        prediction = self.generate_prediction(home_team, away_team, context, competition)
        
        # Step 4: Evaluate
        evaluation = self.evaluate_prediction(prediction)
        
        # Step 5: Refine (if needed)
        final_prediction = prediction
        refined = False
        
        if auto_refine and evaluation["recommendation"] == "REFINE":
            final_prediction = self.refine_prediction(prediction, evaluation)
            refined = True
            
            # Re-evaluate refined prediction
            evaluation = self.evaluate_prediction(final_prediction)
        
        print("\n" + "="*60)
        print(" ✅ AGENT WORKFLOW COMPLETE")
        print("="*60)
        
        return {
            "home_team": home_team,
            "away_team": away_team,
            "competition": competition,
            "prediction": final_prediction,
            "quality_score": evaluation["overall_score"],
            "was_refined": refined,
            "evaluation": evaluation,
        }
    
    def _format_context(
        self,
        home_team: str,
        away_team: str,
        context: Dict[str, any],
    ) -> str:
        """Format retrieved context into a readable string."""
        sections = []
        
        if context.get("home_profile"):
            sections.append(f"HOME TEAM ({home_team}):\n{context['home_profile']}")
        
        if context.get("away_profile"):
            sections.append(f"AWAY TEAM ({away_team}):\n{context['away_profile']}")
        
        if context.get("home_recent"):
            recent = "\n".join(f"  - {m}" for m in context["home_recent"])
            sections.append(f"{home_team} RECENT MATCHES:\n{recent}")
        
        if context.get("away_recent"):
            recent = "\n".join(f"  - {m}" for m in context["away_recent"])
            sections.append(f"{away_team} RECENT MATCHES:\n{recent}")
        
        if context.get("h2h"):
            sections.append(f"HEAD-TO-HEAD:\n{context['h2h']}")
        else:
            sections.append(f"HEAD-TO-HEAD:\nNo record found for {home_team} vs {away_team}.")
        
        return "\n\n".join(sections) if sections else "No context available."