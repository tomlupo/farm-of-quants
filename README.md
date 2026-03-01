# Farm of Quants

AI-powered investment research platform that combines 18 analyst agents for market analysis with automated content generation and optional live trading.

## Architecture

**Analysis pipeline** — 18 LangGraph analyst agents (value, growth, technical, sentiment, etc.) run in parallel, feeding into risk management and portfolio decision-making.

**Content pipeline** — CrewAI agents with CrewFarm reliability patterns (isolated execution, verification gates, retries) generate research reports, Twitter threads, LinkedIn posts, and newsletters from analyst signals.

**Trade execution** — Paper trading by default, with Alpaca API integration for live trading behind a kill switch.

## Quick Start

```bash
# Clone and set up
git clone <repo-url> && cd farm-of-quants
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API keys (at minimum: OPENROUTER_API_KEY)
```

## Usage

### CLI

```bash
# Full pipeline: analyze → trade (simulate) → generate report
python cli.py run NVDA AAPL MSFT

# Analysis only
python cli.py analyze NVDA AAPL

# Generate content from latest signals
python cli.py publish --type twitter NVDA
```

### Streamlit Dashboard

```bash
streamlit run app.py
```

Three tabs: **Signals** (run analysis), **Portfolio** (trade decisions), **Content** (generate reports/social posts).

### Discord Bot

```bash
python discord_bot.py
```

Auto-creates a "Farm" category with channels:
- `#farm-signals` — Post tickers to analyze
- `#farm-trades` — Trade decisions
- `#farm-content` — Request content generation
- `#farm-reports` — Auto-posted research reports
- `#farm-results` — Aggregated output

## Project Structure

```
farm-of-quants/
├── orchestrator.py      # FarmOrchestrator — coordinates all pipelines
├── cli.py               # CLI entry point
├── app.py               # Streamlit dashboard
├── discord_bot.py       # Discord bot
├── fund/
│   ├── agents/          # 18 analyst agents + risk/portfolio managers
│   ├── data/            # Market data models and API client
│   ├── execution/       # Trade executors (simulator, Alpaca)
│   ├── graph/           # LangGraph state and workflow builder
│   ├── llm.py           # OpenRouter LLM configuration
│   └── signal_adapter.py # Bridges LangGraph signals to CrewFarm
├── content/
│   ├── agents.py        # Content creation agents
│   ├── tasks.py         # Content task definitions
│   └── crews/           # Isolated content crew runners
├── crewfarm/            # Reliability module (isolated execution, verification)
│   ├── runner.py        # IsolatedRunner with retry logic
│   ├── verification.py  # Output verification checks
│   ├── state.py         # SQLite state tracking
│   ├── scorers.py       # Autoevals integration
│   └── verifier_agent.py # LLM-based output verification
└── tests/               # Unit tests (13 tests)
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | Yes | LLM access via OpenRouter |
| `FINANCIAL_DATASETS_API_KEY` | For analysis | Market data API |
| `ALPACA_API_KEY` | For live trading | Alpaca broker API |
| `ALPACA_SECRET_KEY` | For live trading | Alpaca broker secret |
| `LIVE_TRADING_ENABLED` | No | Set `true` to enable live trading (default: `false`) |
| `DISCORD_BOT_TOKEN` | For Discord | Discord bot token |
| `DISCORD_GUILD_ID` | For Discord | Target Discord server ID |
| `BRAVE_API_KEY` | For research | Web search for content research |

## Analyst Agents

The analysis pipeline includes agents covering: Ben Graham (value), Warren Buffett (quality), Peter Lynch (growth), Charlie Munger (moats), Phil Fisher (qualitative), Stanley Druckenmiller (macro), George Soros (reflexivity), Ray Dalio (all-weather), Jim Simons (quantitative), Cathie Wood (innovation), Bill Ackman (activist), Michael Burry (contrarian), Joel Greenblatt (magic formula), Aswath Damodaran (valuation), Howard Marks (cycles), John Templeton (global), Martin Shkreli (pharma), and technical/fundamentals/sentiment analysis.

## Testing

```bash
python -m pytest tests/ -v
```

## License

MIT
