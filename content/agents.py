"""Content crew agents — produce research and social content from analyst signals."""

from crewai import Agent, LLM

sonnet = LLM(model="openrouter/anthropic/claude-sonnet-4-6", temperature=0.7)
haiku = LLM(model="openrouter/anthropic/claude-haiku-4-5", temperature=0.3)


def create_research_writer():
    return Agent(
        role="Financial Research Writer",
        goal="Write detailed, data-driven research reports from analyst signals",
        backstory=(
            "You are a senior equity research analyst who writes institutional-quality "
            "research reports. You base every claim on specific data points from the "
            "analyst signals provided. You never speculate beyond the data."
        ),
        llm=sonnet,
        verbose=True,
    )


def create_social_writer():
    return Agent(
        role="Financial Social Media Writer",
        goal="Create engaging social media content from analyst signals",
        backstory=(
            "You are a financial content creator who translates complex analyst signals "
            "into engaging Twitter threads and LinkedIn posts. You lead with the most "
            "interesting data point and keep language accessible."
        ),
        llm=sonnet,
        verbose=True,
    )


def create_newsletter_writer():
    return Agent(
        role="Financial Newsletter Writer",
        goal="Write concise market newsletters from analyst signals",
        backstory=(
            "You write a weekly market newsletter that covers the most important signals "
            "and trades. You organize by conviction level and always include the bull and "
            "bear case for each position."
        ),
        llm=sonnet,
        verbose=True,
    )
