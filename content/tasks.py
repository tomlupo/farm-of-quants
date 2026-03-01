"""Task factories for content crews — each injects analyst signals as context."""

from crewai import Task, Agent


def create_research_report_task(
    signal_summary: str, tickers: list[str], agent: Agent
) -> Task:
    ticker_str = ", ".join(tickers)
    return Task(
        description=(
            f"Write a detailed research report covering: {ticker_str}\n\n"
            f"ANALYST SIGNALS:\n{signal_summary}\n\n"
            "Write an institutional-quality research report with:\n"
            "- Executive summary (2-3 sentences)\n"
            "- Per-ticker analysis section with bull/bear thesis\n"
            "- Data table summarizing all analyst signals\n"
            "- Risk factors\n"
            "- Conclusion with conviction ranking\n\n"
            "REQUIRED OUTPUT FORMAT:\n"
            "STATUS: done\n"
            "CONTENT: <the complete research report>"
        ),
        expected_output=(
            "A complete research report with STATUS: done and "
            "CONTENT: containing the full report."
        ),
        agent=agent,
    )


def create_twitter_task(signal_summary: str, tickers: list[str], agent: Agent) -> Task:
    ticker_str = ", ".join(tickers)
    return Task(
        description=(
            f"Write a Twitter/X thread analyzing: {ticker_str}\n\n"
            f"ANALYST SIGNALS:\n{signal_summary}\n\n"
            "Write a 5-8 tweet thread where:\n"
            "- Tweet 1: Hook with the most interesting signal or consensus\n"
            "- Tweets 2-6: One ticker per tweet with key data\n"
            "- Final tweet: Summary + what you're watching\n"
            "- Each tweet < 280 chars\n"
            "- Number tweets from 2/ onward\n"
            "- Use $TICKER cashtags\n\n"
            "REQUIRED OUTPUT FORMAT:\n"
            "STATUS: done\n"
            "CONTENT: <the complete thread>"
        ),
        expected_output="A Twitter thread with STATUS: done and CONTENT: containing all tweets.",
        agent=agent,
    )


def create_linkedin_task(signal_summary: str, tickers: list[str], agent: Agent) -> Task:
    ticker_str = ", ".join(tickers)
    return Task(
        description=(
            f"Write a LinkedIn post analyzing: {ticker_str}\n\n"
            f"ANALYST SIGNALS:\n{signal_summary}\n\n"
            "Write a professional LinkedIn post (1000-1300 chars) with:\n"
            "- Opening hook (question or bold statement)\n"
            "- 3-5 key data points from analyst signals\n"
            "- Line breaks between sections\n"
            "- Call to action\n"
            "- 3-5 relevant hashtags\n\n"
            "REQUIRED OUTPUT FORMAT:\n"
            "STATUS: done\n"
            "CONTENT: <the complete LinkedIn post>"
        ),
        expected_output="A LinkedIn post with STATUS: done and CONTENT: containing the post.",
        agent=agent,
    )


def create_newsletter_task(
    signal_summary: str, tickers: list[str], agent: Agent
) -> Task:
    ticker_str = ", ".join(tickers)
    return Task(
        description=(
            f"Write a market newsletter covering: {ticker_str}\n\n"
            f"ANALYST SIGNALS:\n{signal_summary}\n\n"
            "Write a newsletter with:\n"
            "- Subject line\n"
            "- Market overview (2-3 sentences)\n"
            "- Top picks section (highest conviction signals)\n"
            "- Watch list (mixed signals, worth monitoring)\n"
            "- Risk section (bearish signals)\n"
            "- One-liner outlook\n\n"
            "REQUIRED OUTPUT FORMAT:\n"
            "STATUS: done\n"
            "CONTENT: <the complete newsletter>"
        ),
        expected_output="A newsletter with STATUS: done and CONTENT: containing the full email.",
        agent=agent,
    )
