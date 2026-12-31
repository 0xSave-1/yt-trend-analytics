"""Command-line entry point for yt-trend-analytics."""

from __future__ import annotations

import argparse
import json
import sys

from .metrics import VideoMetrics, parse_iso_duration, score_video


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="yt-radar",
        description="Compute velocity and breakout outlier scores for YouTube videos.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_dur = sub.add_parser("duration", help="Parse ISO-8601 duration into seconds")
    p_dur.add_argument("value")

    p_score = sub.add_parser("score", help="Score a video by views, subs, age and duration")
    p_score.add_argument("--id", required=True, dest="video_id")
    p_score.add_argument("--views", type=int, required=True)
    p_score.add_argument("--subs", type=int, required=True)
    p_score.add_argument("--age-hours", type=float, required=True)
    p_score.add_argument("--duration", required=True, help="ISO-8601 string, e.g. PT1M58S")

    args = parser.parse_args(argv)
    if args.command == "duration":
        print(json.dumps({"duration_seconds": parse_iso_duration(args.value)}))
        return 0
    if args.command == "score":
        sc = score_video(
            VideoMetrics(
                video_id=args.video_id,
                views=args.views,
                subscribers=args.subs,
                age_hours=args.age_hours,
                duration_seconds=parse_iso_duration(args.duration),
            )
        )
        print(
            json.dumps(
                {
                    "video_id": sc.video_id,
                    "views_per_hour": sc.views_per_hour,
                    "views_per_subscriber": sc.views_per_subscriber,
                    "is_short": sc.is_short,
                    "is_breakout": sc.is_breakout,
                },
                indent=2,
            )
        )
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
