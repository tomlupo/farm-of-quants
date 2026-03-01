"""Social content crew — Twitter threads and LinkedIn posts from analyst signals."""

import logging

from crewfarm import IsolatedRunner, StateTracker
from crewfarm.verification import check_non_empty

from content.agents import create_social_writer
from content.tasks import create_twitter_task, create_linkedin_task

logger = logging.getLogger(__name__)


def run_twitter_thread(
    signal_summary: str, tickers: list[str], tracker: StateTracker
) -> str:
    writer = create_social_writer()
    task = create_twitter_task(signal_summary, tickers, writer)

    runner = IsolatedRunner(state_tracker=tracker, max_retries=2, verbose=True)
    run_id = runner.start_run("content-twitter", f"Thread for {', '.join(tickers)}")

    try:
        output = runner.run_step(
            step_id="write_thread",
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


def run_linkedin_post(
    signal_summary: str, tickers: list[str], tracker: StateTracker
) -> str:
    writer = create_social_writer()
    task = create_linkedin_task(signal_summary, tickers, writer)

    runner = IsolatedRunner(state_tracker=tracker, max_retries=2, verbose=True)
    run_id = runner.start_run("content-linkedin", f"Post for {', '.join(tickers)}")

    try:
        output = runner.run_step(
            step_id="write_post",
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
