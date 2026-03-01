"""Research report crew — generates institutional-quality research from analyst signals."""

import logging

from crewfarm import IsolatedRunner, StateTracker
from crewfarm.verification import check_non_empty

from content.agents import create_research_writer
from content.tasks import create_research_report_task

logger = logging.getLogger(__name__)


def run_research_report(
    signal_summary: str, tickers: list[str], tracker: StateTracker
) -> str:
    writer = create_research_writer()
    task = create_research_report_task(signal_summary, tickers, writer)

    runner = IsolatedRunner(state_tracker=tracker, max_retries=2, verbose=True)
    run_id = runner.start_run(
        "content-research-report", f"Report for {', '.join(tickers)}"
    )

    try:
        output = runner.run_step(
            step_id="write_report",
            agent=writer,
            task=task,
            expects="STATUS: done",
            required_keys=["content"],
            custom_checks=[check_non_empty("content")],
        )
        tracker.complete_run(run_id, status="done")
        return output.get("content", "")
    except RuntimeError as e:
        tracker.complete_run(run_id, status="failed")
        logger.error("Research report failed: %s", e)
        raise
