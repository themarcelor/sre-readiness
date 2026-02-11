from __future__ import annotations

import argparse
import os
from pathlib import Path

from sre_readiness.catalog.service_catalog import ServiceCatalog
from sre_readiness.checks.registry import CHECKERS
from sre_readiness.crawlers.registry import CRAWLERS
from sre_readiness.reporter.reporter import generate_report, post_leaderboard, send_notifications
from sre_readiness.scoring.engine import ScoreEngine
from sre_readiness.storage.store import InMemoryStore
from sre_readiness.telemetry import emit_scorecards

DEFAULT_CATALOG = Path(__file__).resolve().parent.parent.parent / "sample_data" / "services.json"


def _catalog_path(args: argparse.Namespace) -> Path:
    env = os.environ.get("CATALOG_PATH")
    if env:
        return Path(env)
    return args.catalog


def build_engine() -> ScoreEngine:
    store = InMemoryStore()
    for crawler in CRAWLERS.values():
        crawler.initialize_clients()
    return ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=store)


def cmd_crawl(args: argparse.Namespace) -> None:
    catalog = ServiceCatalog(_catalog_path(args))
    services = catalog.load()
    engine = build_engine()
    engine.crawl(services)
    print(f"Crawled {len(services)} services with {len(CRAWLERS)} crawlers.")

    if args.score:
        scorecards = engine.score(services)
        emit_scorecards(scorecards, services)
        _print_scorecards(scorecards)


def cmd_score(args: argparse.Namespace) -> None:
    catalog = ServiceCatalog(_catalog_path(args))
    services = catalog.load()
    engine = build_engine()
    engine.crawl(services)
    scorecards = engine.score(services)
    emit_scorecards(scorecards, services)
    _print_scorecards(scorecards)


def cmd_report(args: argparse.Namespace) -> None:
    catalog = ServiceCatalog(_catalog_path(args))
    services = catalog.load()
    engine = build_engine()
    engine.crawl(services)
    scorecards = engine.score(services)
    emit_scorecards(scorecards, services)

    post_leaderboard(scorecards)
    generate_report(scorecards)
    send_notifications(scorecards)


def cmd_serve(args: argparse.Namespace) -> None:
    from sre_readiness.api import serve
    serve(port=args.port)


def _print_scorecards(scorecards: list) -> None:
    for sc in scorecards:
        print(f"\n{'=' * 50}")
        print(f"Service: {sc.service_name}")
        print(f"Score:   {sc.percent_score:.1f}% ({sc.status.value})")
        for name, result in sc.check_results.items():
            print(f"  [{name}] {result.message} (score={result.state:.1f}, weight={result.weight})")


def main() -> None:
    # Allow EXECUTION_MODE env var to set a default command
    exec_mode = os.environ.get("EXECUTION_MODE", "").lower()
    mode_to_command = {
        "crawler": "crawl",
        "reporter": "report",
        "api": "serve",
    }

    parser = argparse.ArgumentParser(description="SRE Production Readiness Automation")
    parser.add_argument(
        "--catalog",
        type=Path,
        default=DEFAULT_CATALOG,
        help="Path to service catalog JSON file",
    )
    subparsers = parser.add_subparsers(dest="command")

    crawl_parser = subparsers.add_parser("crawl", help="Run crawlers against service catalog")
    crawl_parser.add_argument(
        "--score", action="store_true", help="Also run scoring after crawling"
    )

    subparsers.add_parser("score", help="Run checks and display scorecards")
    subparsers.add_parser("report", help="Generate and send reports")

    serve_parser = subparsers.add_parser("serve", help="Start the HTTP API server")
    serve_parser.add_argument(
        "--port", type=int, default=int(os.environ.get("API_PORT", "8080")),
        help="Port to listen on (default: 8080)",
    )

    args = parser.parse_args()

    # Fall back to EXECUTION_MODE if no subcommand was given
    if not args.command:
        args.command = mode_to_command.get(exec_mode)
    if not args.command:
        parser.print_help()
        raise SystemExit(1)

    # Ensure --score attr exists even when not using crawl subcommand
    if not hasattr(args, "score"):
        args.score = False
    if not hasattr(args, "port"):
        args.port = int(os.environ.get("API_PORT", "8080"))

    commands = {
        "crawl": cmd_crawl,
        "score": cmd_score,
        "report": cmd_report,
        "serve": cmd_serve,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
