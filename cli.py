"""CLI entry point for farm-of-quants."""

import argparse
import json
import logging

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


def cmd_run(args):
    from orchestrator import FarmOrchestrator

    orch = FarmOrchestrator()
    try:
        result = orch.run_full(
            tickers=args.tickers,
            trade_mode=args.trade_mode,
            selected_analysts=args.analysts.split(",") if args.analysts else None,
        )
        print(json.dumps(result, indent=2, default=str))
    finally:
        orch.close()


def cmd_analyze(args):
    from orchestrator import FarmOrchestrator

    orch = FarmOrchestrator()
    try:
        result = orch.run_analysis(
            tickers=args.tickers,
            selected_analysts=args.analysts.split(",") if args.analysts else None,
        )
        from fund.signal_adapter import signals_to_summary

        print(signals_to_summary(result["analyst_signals"]))
    finally:
        orch.close()


def cmd_publish(args):
    from orchestrator import FarmOrchestrator

    orch = FarmOrchestrator()
    try:
        # Get latest signals from DB
        # For now, just print a message
        print("Content generation from stored signals — coming soon")
    finally:
        orch.close()


def main():
    parser = argparse.ArgumentParser(
        description="Farm of Quants — AI hedge fund + research"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # run
    run_parser = sub.add_parser(
        "run", help="Full pipeline: analysis → trades → content"
    )
    run_parser.add_argument("tickers", nargs="+", help="Stock tickers (e.g. NVDA AAPL)")
    run_parser.add_argument(
        "--trade-mode", default="simulate", choices=["simulate", "live", "alert"]
    )
    run_parser.add_argument(
        "--analysts", default=None, help="Comma-separated analyst keys"
    )
    run_parser.set_defaults(func=cmd_run)

    # analyze
    analyze_parser = sub.add_parser(
        "analyze", help="Analysis only — no trades or content"
    )
    analyze_parser.add_argument("tickers", nargs="+")
    analyze_parser.add_argument("--analysts", default=None)
    analyze_parser.set_defaults(func=cmd_analyze)

    # publish
    publish_parser = sub.add_parser(
        "publish", help="Generate content from latest signals"
    )
    publish_parser.add_argument(
        "--type", default="summary", help="Content types (comma-separated)"
    )
    publish_parser.set_defaults(func=cmd_publish)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
