"""Pure analytics helpers: ISO-8601 durations, outlier ratios, quota batching & filtering."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

ISO_DURATION_RE = re.compile(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")
DEFAULT_BLOCK_TERMS = (
    "roblox",
    "minecraft",
    "gacha",
    "brookhaven",
    "sprunki",
    "skibidi",
    "gameplay",
    "walkthrough",
    "movie recap",
)


@dataclass(frozen=True)
class VideoMetrics:
    """Normalized metrics fetched from YouTube Data API v3."""

    video_id: str
    views: int
    subscribers: int
    age_hours: float
    duration_seconds: int


@dataclass(frozen=True)
class VideoScore:
    """Computed velocity and breakout outlier metrics."""

    video_id: str
    views_per_hour: float
    views_per_subscriber: float
    is_short: bool
    is_breakout: bool


def parse_iso_duration(duration: str) -> int:
    """Parse an ISO-8601 YouTube duration string (e.g. PT1M45S) into seconds."""
    match = ISO_DURATION_RE.match((duration or "").strip())
    if not match:
        return 0
    hours, minutes, seconds = (int(part) if part else 0 for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def chunk_ids(video_ids: Sequence[str], batch_size: int = 50) -> list[list[str]]:
    """Split video IDs into deduplicated YouTube API batches (max 50 per call)."""
    if batch_size < 1 or batch_size > 50:
        raise ValueError("YouTube Data API batch_size must be between 1 and 50")
    unique = list(dict.fromkeys(v.strip() for v in video_ids if v and v.strip()))
    return [unique[i : i + batch_size] for i in range(0, len(unique), batch_size)]


def is_blocked_topic(
    title: str,
    tags: Iterable[str] = (),
    block_terms: Iterable[str] = DEFAULT_BLOCK_TERMS,
) -> bool:
    """Detect excluded niches hidden in either video titles or metadata tags."""
    haystack = f"{title} {' '.join(tags)}".lower()
    return any(term.lower() in haystack for term in block_terms)


def score_video(metrics: VideoMetrics, min_breakout_ratio: float = 20.0) -> VideoScore:
    """Compute velocity (views/hour) and small-channel breakout multiplier."""
    safe_hours = max(float(metrics.age_hours), 1.0)
    safe_subs = max(int(metrics.subscribers), 500)
    vph = round(metrics.views / safe_hours, 1)
    ratio = round(metrics.views / safe_subs, 2)
    return VideoScore(
        video_id=metrics.video_id,
        views_per_hour=vph,
        views_per_subscriber=ratio,
        is_short=metrics.duration_seconds <= 185,
        is_breakout=ratio >= min_breakout_ratio and vph >= 1000.0,
    )
