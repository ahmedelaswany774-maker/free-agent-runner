#!/usr/bin/env python3
"""Summarise Cline CLI token usage per model.

Reads the session files Cline writes under ~/.cline/data/sessions (or a directory
given with --dir) and prints one line per model plus a total, so it is easy to see
how much of a free-tier budget a task actually spent.
"""
import argparse
import json
from pathlib import Path


def as_int(value):
    """Return value as an int, or 0 when it is missing or not numeric."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def parse_sessions(sessions_dir):
    """Aggregate sessions, input tokens and output tokens per model."""
    models = {}
    if not sessions_dir.exists() or not sessions_dir.is_dir():
        return models

    for json_path in sessions_dir.glob("**/*.json"):
        try:
            with json_path.open(encoding="utf-8") as stream:
                data = json.load(stream)
        except (OSError, ValueError):
            continue

        if not isinstance(data, dict):
            continue

        model = data.get("model") or "unknown"
        metadata = data.get("metadata")
        aggregate = metadata.get("aggregateUsage") if isinstance(metadata, dict) else None
        if not isinstance(aggregate, dict):
            aggregate = {}

        stats = models.setdefault(model, {"sessions": 0, "input_tokens": 0, "output_tokens": 0})
        stats["sessions"] += 1
        stats["input_tokens"] += as_int(aggregate.get("inputTokens"))
        stats["output_tokens"] += as_int(aggregate.get("outputTokens"))

    return models


def main():
    parser = argparse.ArgumentParser(description="Token usage per model from Cline CLI sessions.")
    parser.add_argument(
        "--dir",
        default=str(Path.home() / ".cline" / "data" / "sessions"),
        help="Sessions directory to read (default: ~/.cline/data/sessions)",
    )
    args = parser.parse_args()

    models = parse_sessions(Path(args.dir).expanduser())

    total_sessions = total_input = total_output = 0
    for model, stats in sorted(models.items(), key=lambda item: item[1]["input_tokens"], reverse=True):
        print(f"{model} | {stats['sessions']} | {stats['input_tokens']} | {stats['output_tokens']}")
        total_sessions += stats["sessions"]
        total_input += stats["input_tokens"]
        total_output += stats["output_tokens"]
    print(f"TOTAL | {total_sessions} | {total_input} | {total_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
