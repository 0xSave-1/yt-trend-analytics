<p align="center">
  <h1>yt-trend-analytics</h1>
  <p>Quota-aware YouTube Data API v3 analytics toolkit: velocity scoring, small-channel outlier detection &amp; metadata tag filtering.</p>
</p>

<p align="center">
  <a href="https://github.com/0xSave-1/yt-trend-analytics/actions/workflows/ci.yml"><img src="https://github.com/0xSave-1/yt-trend-analytics/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.11%20|%203.12-161b22?style=flat-square&logo=python&logoColor=3fb950" alt="Python" />
  <img src="https://img.shields.io/badge/code%20style-ruff-161b22?style=flat-square" alt="Ruff" />
  <img src="https://img.shields.io/badge/license-MIT-3fb950?style=flat-square" alt="MIT License" />
</p>

---

## Pipeline Flow

```mermaid
flowchart LR
    A["Search Query Matrix"] --> B["chunk_ids()<br/>dedup + max 50/call"]
    B --> C["Hydrate Metadata<br/>tags · stats · ISO duration"]
    C --> D["is_blocked_topic()<br/>title + hidden tag filter"]
    D --> E["score_video()<br/>views/h &amp; views/sub outlier"]
```

## Key Features

- **Quota-safe batching:** deduplicates IDs and strictly enforces YouTube's 50-ID per `videos.list` limit (1 unit/call).
- **Hidden-tag spam filtering:** catches excluded gaming/template niches even when omitted from video titles.
- **Breakout scoring:** ranks videos by `views/hour` velocity and `views/subscriber` ratio (with a `500`-sub floor to avoid division spikes on fresh channels).

## Quickstart

```bash
pip install -e .
pytest -v
yt-radar score --id demo --views 840000 --subs 1220 --age-hours 31.6 --duration PT2M25S
```

## License

MIT © 2027 [0xSave-1](https://github.com/0xSave-1)
