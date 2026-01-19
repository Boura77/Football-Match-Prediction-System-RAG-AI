"""
Football Prediction Engine - Streamlit App

Simple interface to predict Premier League match outcomes.

Usage:
    streamlit run app.py
"""

import streamlit as st
from src.agent.prediction_agent import PredictionAgent
from src.rag.vector_store import VectorStore

# Page config
st.set_page_config(
    page_title="Football Prediction Engine",
    page_icon="⚽",
    layout="centered"
)

# Initialize (cached so it only runs once)
@st.cache_resource
def load_agent():
    """Load the prediction agent."""
    return PredictionAgent()

@st.cache_resource
def load_vector_store():
    """Load the vector store."""
    return VectorStore()

# Load resources
agent = load_agent()
store = load_vector_store()

# Title
st.title("⚽ Football Prediction Engine")
st.markdown("AI-powered match outcome predictions")

# Divider
st.divider()

# Get upcoming matches
upcoming_matches = store.get_upcoming_matches(competition="PL", limit=20)

if not upcoming_matches:
    st.error("❌ No upcoming matches found. Please run data ingestion first.")
    st.code("python scripts/ingest_historical_data.py --competition PL", language="bash")
    st.stop()

# Create match options for dropdown
match_options = {}
for match in upcoming_matches:
    match_label = f"{match['home_team']} vs {match['away_team']} ({match['date']})"
    match_options[match_label] = match

# Dropdown to select match
st.subheader("📅 Select Upcoming Match")
selected_match_label = st.selectbox(
    "Choose a fixture:",
    options=list(match_options.keys()),
    index=0
)

selected_match = match_options[selected_match_label]

# Display match details
st.markdown(f"**Home Team:** {selected_match['home_team']}")
st.markdown(f"**Away Team:** {selected_match['away_team']}")
st.markdown(f"**Date:** {selected_match['date']} at {selected_match['time']}")


st.divider()

# Predict button
if st.button("🔮 Predict Match Outcome", type="primary", use_container_width=True):
    
    with st.spinner("🤖 Agent is analyzing the match..."):
        # Run prediction
        result = agent.predict(
            home_team=selected_match['home_team'],
            away_team=selected_match['away_team'],
            competition="Premier League",
            auto_refine=True
        )
    
    # Display results
    st.success("✅ Prediction Complete!")
    
    st.divider()
    
    # Show prediction
    st.subheader("📊 Prediction")
    st.text(result['prediction'])
    
    st.divider()
    
    # Show metadata
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Quality Score", f"{result['quality_score']}/10")
    with col2:
        st.metric("Was Refined", "Yes" if result['was_refined'] else "No")

# Footer
st.divider()
st.caption("Powered by Claude Sonnet 4 & ChromaDB")