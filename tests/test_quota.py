import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUOTA = ROOT / "quota.py"


def write_session(directory, session_id, model, input_tokens=None, output_tokens=None):
    """Create one Cline-shaped session file under directory/<id>/<id>.json."""
    session_dir = Path(directory) / session_id
    session_dir.mkdir(parents=True, exist_ok=True)
    payload = {"model": model}
    if input_tokens is not None or output_tokens is not None:
        payload["metadata"] = {
            "aggregateUsage": {"inputTokens": input_tokens, "outputTokens": output_tokens}
        }
    (session_dir / f"{session_id}.json").write_text(json.dumps(payload), encoding="utf-8")


def run_quota(directory):
    result = subprocess.run(
        [sys.executable, str(QUOTA), "--dir", str(directory)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip().splitlines()


class QuotaTests(unittest.TestCase):
    def test_per_model_lines_and_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_session(tmp, "a", "model-a", 100, 10)
            write_session(tmp, "b", "model-a", 50, 5)
            write_session(tmp, "c", "model-b", 20, 2)
            lines = run_quota(tmp)
            self.assertEqual(lines[0], "model-a | 2 | 150 | 15")
            self.assertEqual(lines[1], "model-b | 1 | 20 | 2")
            self.assertEqual(lines[2], "TOTAL | 3 | 170 | 17")

    def test_missing_usage_counts_as_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_session(tmp, "x", "model-c")
            lines = run_quota(tmp)
            self.assertEqual(lines[0], "model-c | 1 | 0 | 0")
            self.assertEqual(lines[1], "TOTAL | 1 | 0 | 0")

    def test_empty_directory_prints_zero_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_quota(tmp), ["TOTAL | 0 | 0 | 0"])

    def test_broken_json_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_session(tmp, "ok", "model-d", 5, 1)
            (Path(tmp) / "bad").mkdir()
            (Path(tmp) / "bad" / "bad.json").write_text("{not json", encoding="utf-8")
            lines = run_quota(tmp)
            self.assertEqual(lines[0], "model-d | 1 | 5 | 1")


if __name__ == "__main__":
    unittest.main()
