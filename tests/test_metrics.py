from __future__ import annotations

import pytest

from yt_analytics.cli import main as cli_main
from yt_analytics.metrics import (
    VideoMetrics,
    chunk_ids,
    is_blocked_topic,
    parse_iso_duration,
    score_video,
)


def test_parse_iso_duration() -> None:
    assert parse_iso_duration("PT45S") == 45
    assert parse_iso_duration("PT2M5S") == 125
    assert parse_iso_duration("PT1H10M") == 4200
    assert parse_iso_duration("INVALID") == 0


def test_chunk_ids_deduplicates_and_caps_at_50() -> None:
    raw = [f"vid{i:03d}" for i in range(60)] + ["vid000", "vid001", ""]
    batches = chunk_ids(raw, batch_size=50)
    assert [len(b) for b in batches] == [50, 10]
    with pytest.raises(ValueError):
        chunk_ids(["a"], batch_size=51)


def test_is_blocked_topic_catches_hidden_tags() -> None:
    assert is_blocked_topic("Clean Title", tags=["story", "Roblox"]) is True
    assert is_blocked_topic("Original 2D Mystery", tags=["animation", "thriller"]) is False


def test_score_video_identifies_breakout_short() -> None:
    sc = score_video(
        VideoMetrics(
            video_id="demo123",
            views=840_000,
            subscribers=1_220,
            age_hours=31.6,
            duration_seconds=145,
        )
    )
    assert sc.is_short is True
    assert sc.is_breakout is True
    assert sc.views_per_hour > 26_000
    assert sc.views_per_subscriber > 680


def test_cli_score_runs_cleanly(capsys: pytest.CaptureFixture[str]) -> None:
    rc = cli_main(
        [
            "score", "--id", "abc", "--views", "150000",
            "--subs", "1000", "--age-hours", "24", "--duration", "PT1M30S",
        ]
    )
    assert rc == 0
    assert '"is_breakout": true' in capsys.readouterr().out
