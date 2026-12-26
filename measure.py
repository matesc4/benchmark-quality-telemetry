"""Measure two counters on generated service logs. No files or services are read."""
import argparse
import json
from pathlib import Path
import platform
from time import perf_counter_ns

SIZES = {"Warm": 10_000, "T1": 40_000, "T2": 80_000, "T3": 120_000, "T4": 160_000}
REPEATS = 5


def measure():
    rows = []
    for index, (task, lines) in enumerate(SIZES.items()):
        # Exactly one ERROR per ten lines. All lines end in LF.
        data = (b"INFO request ok\n" * 9 + b"ERROR request failed\n") * (lines // 10)
        methods = [("Count", lambda: data.count(b"ERROR ")),
                   ("Lines", lambda: sum(row.startswith(b"ERROR ") for row in data.splitlines()))]
        for model, count in (methods[::-1] if index % 2 else methods):
            start = perf_counter_ns()
            values = [count() for _ in range(REPEATS)]
            elapsed = perf_counter_ns() - start
            rows.append(dict(model=model, task=task, elapsed_ns=elapsed, values=values))
    return dict(python=platform.python_version(), implementation=platform.python_implementation(),
                os=platform.system(), release=platform.release(), arch=platform.machine(),
                timer="perf_counter_ns", repeats=REPEATS, lines=SIZES, rows=rows)


def audit_input(raw, omit_last=False):
    records = []
    for row in raw["rows"]:
        task = row["task"]
        if omit_last and (row["model"], task) == ("Count", "T4"):
            continue  # Deliberately incomplete copy. Preserve the full measurement.
        correct = row["values"] == [raw["lines"][task] // 10] * raw["repeats"]
        records.append(dict(model=row["model"], task=task,
                            phase="warmup" if task == "Warm" else "measure",
                            status="correct" if correct else "wrong",
                            ms=round(row["elapsed_ns"] / 1_000_000)))
    return dict(models=["Count", "Lines"], tasks=[k for k in raw["lines"] if k != "Warm"],
                records=records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New folder / Neues Verzeichnis")
    directory = parser.parse_args().output
    directory.mkdir()
    raw = measure()
    for name, result in (("raw", raw), ("full", audit_input(raw)), ("local", audit_input(raw, True))):
        (directory / (name + ".json")).write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
