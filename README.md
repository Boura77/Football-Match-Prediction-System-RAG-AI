# Football Match Prediction Engine

An AI-powered football match prediction system for Premier League and Champions League matches. Built to demonstrate proficiency in prompt engineering, prompt evaluation, MCP (Model Context Protocol), RAG (Retrieval Augmented Generation), and agent workflows.

## Features

- **Match Predictions**: Win/Draw/Loss predictions with probability scores
- **RAG-Powered Context**: Historical match data retrieval using ChromaDB
- **Real-Time Data**: MCP server integration with Football-Data.org API
- **Evaluation Framework**: Accuracy tracking, Brier scores, and calibration analysis
- **Interactive UI**: Streamlit dashboard for predictions and analytics

## Tech Stack

- **Language**: Python 3.11+
- **LLM**: Claude API (Anthropic)
- **Vector Database**: ChromaDB
- **Data Source**: Football-Data.org API
- **UI**: Streamlit
- **Database**: SQLite

## Project Structure

```
football-prediction-engine/
├── src/
│   ├── mcp_servers/       # MCP server implementations
│   ├── rag/               # RAG system (ChromaDB, embeddings)
│   ├── prompts/           # Prompt templates and versions
│   ├── agents/            # Workflow orchestration
│   ├── evaluation/        # Metrics and accuracy tracking
│   └── utils/             # Helper functions
├── data/                  # ChromaDB and SQLite storage
├── app/                   # Streamlit application
├── scripts/               # Data ingestion and maintenance
├── tests/                 # Unit and integration tests
└── notebooks/             # Exploration and analysis
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/football-prediction-engine.git
cd football-prediction-engine
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 5. Get API Keys

- **Football-Data.org**: Register at https://www.football-data.org/ (free tier)
- **Anthropic**: Get API key from https://console.anthropic.com/

### 6. Initialize the database and ingest data

```bash
python scripts/ingest_historical_data.py
```

### 7. Run the application

```bash
streamlit run app/streamlit_app.py
```

## Usage

1. Select an upcoming Premier League or Champions League match
2. View the AI-generated prediction with probabilities
3. Explore the reasoning and key factors
4. Track prediction accuracy over time in the dashboard

## Skills Demonstrated

| Skill | Implementation |
|-------|----------------|
| Prompt Engineering | Multi-stage prompts with chain-of-thought reasoning |
| Prompt Evaluation | Brier scores, calibration curves, A/B testing |
| MCP | Custom server for Football-Data.org integration |
| RAG | ChromaDB with semantic search over match history |
| Workflows & Agents | 10-step orchestrated prediction pipeline |

## License

MIT License

## Author

Your Name - [GitHub](https://github.com/yourusername) | [LinkedIn](https://linkedin.com/in/yourprofile)
