from __future__ import annotations

from sre_readiness.models.scorecard import ReadinessScorecard


def post_leaderboard(scorecards: list[ReadinessScorecard]) -> None:
    # TODO: integrate with Slack
    print("Leaderboard (stub):")
    sorted_cards = sorted(scorecards, key=lambda s: s.percent_score, reverse=True)
    for i, sc in enumerate(sorted_cards, 1):
        print(f"  {i}. {sc.service_name}: {sc.percent_score:.1f}% [{sc.status.value}]")


def generate_report(scorecards: list[ReadinessScorecard]) -> None:
    # TODO: generate HTML/PDF report
    print("Report generation is not yet implemented.")


def send_notifications(scorecards: list[ReadinessScorecard]) -> None:
    # TODO: send notifications
    print("Notifications are not yet implemented.")
