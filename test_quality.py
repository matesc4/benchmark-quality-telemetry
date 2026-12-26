import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from quality import analyze, render

ROOT = Path(__file__).resolve().parent
SCRIPT = "quality.py"


def fixture(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text("utf8"))


class Cases(unittest.TestCase):
    def test_local_measurements_and_deliberate_omission(self):
        from measure import audit_input
        raw = json.loads((ROOT / "evidence/raw.json").read_text("utf8"))
        full = json.loads((ROOT / "evidence/full.json").read_text("utf8"))
        self.assertEqual(full, audit_input(raw))
        self.assertEqual(analyze(full)["leaders"], ["Count", "Lines"])
        partial = fixture("local")
        self.assertEqual(partial, audit_input(raw, omit_last=True))
        report = analyze(partial)
        self.assertEqual(report["results"][0]["missing"], ["T4"])
        self.assertEqual(report["leaders"], [])

    def test_outage_is_not_wrong(self):
        report = analyze(fixture("outage"))
        a = report["results"][0]
        self.assertEqual((a["hits"], a["valid"], a["infra"]), (3, 3, ["T2"]))
        self.assertFalse(report["leaders"])

    def test_warmups_reverse_naive_result(self):
        report = analyze(fixture("warmup"))
        a, b = report["results"]
        self.assertEqual((a["raw_hits"], b["raw_hits"], a["raw_count"], b["raw_count"]), (4, 5, 6, 6))
        self.assertEqual((a["hits"], b["hits"]), (4, 3))
        self.assertEqual(report["leaders"], ["A"])

    def test_incomplete(self):
        report = analyze(fixture("missing"))
        self.assertEqual(report["results"][0]["missing"], ["T3", "T4"])
        self.assertFalse(report["leaders"])

    def test_zero_and_null(self):
        report = analyze(fixture("telemetry"))
        a = report["results"][0]
        self.assertEqual((a["sum_ms"], a["timed"], a["mean_ms"]), (210, 3, 70))
        self.assertEqual(report["leaders"], ["A", "B"])

    def test_complete(self):
        report = analyze(fixture("complete"))
        self.assertEqual(report["leaders"], ["A"])
        self.assertEqual(report["results"][0]["mean_ms"], 100)

    def test_no_measurements(self):
        report = analyze(dict(fixture("outage"), records=[]))
        self.assertIsNone(report["results"][1]["mean_ms"])
        self.assertEqual(report["results"][1]["missing"], ["T1", "T2", "T3", "T4"])
        self.assertFalse(report["leaders"])

    def test_unavailable_times_do_not_change_hits(self):
        data = fixture("complete")
        for r in data["records"]:
            r["ms"] = None
        report = analyze(data)
        self.assertIsNone(report["results"][0]["mean_ms"])
        self.assertEqual(report["leaders"], ["A"])

    def test_non_scoring_times_excluded(self):
        data = fixture("outage")
        for r in data["records"]:
            if r["phase"] == "warmup" or r["status"] == "infra_error":
                r["ms"] = 80000
        self.assertEqual(analyze(data)["results"][0]["sum_ms"], 280)

    def test_duplicate_measurement(self):
        data = fixture("complete")
        data["records"].append(data["records"][1])
        with self.assertRaises(ValueError):
            analyze(data)

    def test_bad_values(self):
        for field, bad in [("status", "ok"), ("ms", True), ("ms", -1), ("ms", 1.2), ("phase", "test"),
                           ("task", "T9"), ("model", "C"), ("unknown", None)]:
            data = fixture("complete")
            data["records"][1][field] = bad
            with self.assertRaises(ValueError):
                analyze(data)

    def test_bad_plan(self):
        for change in [dict(models=[]), dict(tasks=["T1", "T1"]), dict(tasks=[]), dict(extra=1)]:
            with self.assertRaises(ValueError):
                analyze(dict(fixture("complete"), **change))

    def test_offline_copy(self):
        page = (ROOT / "index.html").read_text("utf8")
        data = page.split('<script id="data" type="application/json">')[1].split('</script>')[0]
        self.assertEqual(json.loads(data), {p.stem: fixture(p.stem) for p in (ROOT / "examples").glob("*.json")})
        for marker in ["https://", "http://", "fetch(", "WebSocket(", "XMLHttpRequest"]:
            self.assertNotIn(marker, page)

    def test_cli_examples(self):
        for path in (ROOT / "examples").glob("*.json"):
            for lang in ["de", "en"]:
                args = [sys.executable, "-B", str(ROOT / SCRIPT), str(path), "--lang", lang]
                result = subprocess.run(args + ["--json"], check=True, capture_output=True, timeout=10)
                report = analyze(fixture(path.stem))
                self.assertEqual(json.loads(result.stdout), report)
                readable = subprocess.run(args, check=True, capture_output=True, timeout=10,
                                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                self.assertEqual(readable.stdout.decode().splitlines(), render(report, lang == "de").splitlines())

    def test_invalid_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            for value in [b"{", b'{"a":1,"a":2}', b"\xff", b"[]"]:
                path.write_bytes(value)
                p = subprocess.run([sys.executable, "-B", str(ROOT / SCRIPT), str(path)],
                                   capture_output=True, timeout=10)
                self.assertEqual(p.returncode, 2)
                self.assertIn(b"Invalid input", p.stderr)
                self.assertFalse(p.stdout)


if __name__ == "__main__":
    unittest.main()
