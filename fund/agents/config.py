"""Analyst agent configuration — maps names to node functions."""

from fund.agents.warren_buffett import warren_buffett_agent
from fund.agents.ben_graham import ben_graham_agent
from fund.agents.bill_ackman import bill_ackman_agent
from fund.agents.cathie_wood import cathie_wood_agent
from fund.agents.charlie_munger import charlie_munger_agent
from fund.agents.michael_burry import michael_burry_agent
from fund.agents.mohnish_pabrai import mohnish_pabrai_agent
from fund.agents.peter_lynch import peter_lynch_agent
from fund.agents.phil_fisher import phil_fisher_agent
from fund.agents.rakesh_jhunjhunwala import rakesh_jhunjhunwala_agent
from fund.agents.stanley_druckenmiller import stanley_druckenmiller_agent
from fund.agents.technicals import technical_analyst_agent
from fund.agents.fundamentals import fundamentals_analyst_agent
from fund.agents.valuation import valuation_analyst_agent
from fund.agents.sentiment import sentiment_analyst_agent
from fund.agents.news_sentiment import news_sentiment_agent
from fund.agents.growth_agent import growth_analyst_agent


ANALYST_CONFIG = {
    "warren_buffett": {
        "display_name": "Warren Buffett",
        "agent_func": warren_buffett_agent,
    },
    "ben_graham": {
        "display_name": "Ben Graham",
        "agent_func": ben_graham_agent,
    },
    "bill_ackman": {
        "display_name": "Bill Ackman",
        "agent_func": bill_ackman_agent,
    },
    "cathie_wood": {
        "display_name": "Cathie Wood",
        "agent_func": cathie_wood_agent,
    },
    "charlie_munger": {
        "display_name": "Charlie Munger",
        "agent_func": charlie_munger_agent,
    },
    "michael_burry": {
        "display_name": "Michael Burry",
        "agent_func": michael_burry_agent,
    },
    "mohnish_pabrai": {
        "display_name": "Mohnish Pabrai",
        "agent_func": mohnish_pabrai_agent,
    },
    "peter_lynch": {
        "display_name": "Peter Lynch",
        "agent_func": peter_lynch_agent,
    },
    "phil_fisher": {
        "display_name": "Phil Fisher",
        "agent_func": phil_fisher_agent,
    },
    "rakesh_jhunjhunwala": {
        "display_name": "Rakesh Jhunjhunwala",
        "agent_func": rakesh_jhunjhunwala_agent,
    },
    "stanley_druckenmiller": {
        "display_name": "Stanley Druckenmiller",
        "agent_func": stanley_druckenmiller_agent,
    },
    "technical_analyst": {
        "display_name": "Technical Analyst",
        "agent_func": technical_analyst_agent,
    },
    "fundamentals_analyst": {
        "display_name": "Fundamentals Analyst",
        "agent_func": fundamentals_analyst_agent,
    },
    "valuation_analyst": {
        "display_name": "Valuation Analyst",
        "agent_func": valuation_analyst_agent,
    },
    "sentiment_analyst": {
        "display_name": "Sentiment Analyst",
        "agent_func": sentiment_analyst_agent,
    },
    "news_sentiment_analyst": {
        "display_name": "News Sentiment",
        "agent_func": news_sentiment_agent,
    },
    "growth_analyst": {
        "display_name": "Growth Analyst",
        "agent_func": growth_analyst_agent,
    },
}


def get_analyst_nodes() -> dict[str, tuple[str, callable]]:
    """Get mapping of analyst keys to (node_name, agent_func) tuples."""
    return {
        key: (f"{key}_agent", config["agent_func"])
        for key, config in ANALYST_CONFIG.items()
    }
