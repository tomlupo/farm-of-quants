"""Newsletter crew — weekly market digest from analyst signals."""

import logging

from crewfarm import IsolatedRunner, StateTracker
from crewfarm.verification import check_non_empty

from content.agents import create_newsletter_writer
from content.tasks import create_newsletter_task

logger = logging.getLogger(__name__)


def run_newsletter(
    signal_summary: str, tickers: list[str], tracker: StateTracker
) -> str:
    writer = create_newsletter_writer()
    task = create_newsletter_task(signal_summary, tickers, writer)

    runner = IsolatedRunner(state_tracker=tracker, max_retries=2, verbose=True)
    run_id = runner.start_run(
        "content-newsletter", f"Newsletter for {', '.join(tickers)}"
    )

    try:
        output = runner.run_step(
            step_id="write_newsletter",
            agent=writer,
            task=task,
            expects="STATUS: done",
            required_keys=["content"],
            custom_checks=[check_non_empty("content")],
        )
        tracker.complete_run(run_id, status="done")
        return output.get("content", "")
    except RuntimeError:
        tracker.complete_run(run_id, status="failed")
        raise
