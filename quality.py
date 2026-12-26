"""Audit benchmark coverage. Messreihen prüfen."""

import argparse
import json
from pathlib import Path
import re
import sys


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,23}", value)


def analyze(data):
    """Report quality and telemetry separately. Never silently fill missing measurements."""
    validate(type(data) is dict and set(data) == {"models", "tasks", "records"}, "schema")
    models, tasks, records = data["models"], data["tasks"], data["records"]
    for field, values in [("models", models), ("tasks", tasks)]:
        validate(type(values) is list and 1 <= len(values) <= 100 and all(map(valid_id, values))
                 and len(set(values)) == len(values), field)
    validate(type(records) is list and len(records) <= 20000, "records")
    groups = {model: [] for model in models}
    measured = {model: {} for model in models}
    for row in records:
        validate(type(row) is dict and set(row) == {"model", "task", "phase", "status", "ms"}, "record")
        model, task, ms = row["model"], row["task"], row["ms"]
        validate(valid_id(model) and model in groups and valid_id(task), "model/task")
        validate(row["phase"] in ("warmup", "measure"), "phase")
        validate(row["status"] in ("correct", "wrong", "infra_error"), "status")
        validate(ms is None or (type(ms) is int and 0 <= ms <= 86400000), "ms")
        groups[model].append(row)
        if row["phase"] == "measure":
            validate(task in tasks and task not in measured[model], "task")
            measured[model][task] = row

    output = []
    for model in models:
        rows, trials = groups[model], measured[model]
        failures = [t for t in tasks if t in trials and trials[t]["status"] == "infra_error"]
        missing = [t for t in tasks if t not in trials]
        valid = [r for r in trials.values() if r["status"] != "infra_error"]
        times = [r["ms"] for r in valid if r["ms"] is not None]
        output.append({
            "model": model, "raw_hits": sum(r["status"] == "correct" for r in rows),
            "raw_count": len(rows), "warmups": len(rows) - len(trials),
            "infra": failures, "missing": missing, "valid": len(valid),
            "hits": sum(r["status"] == "correct" for r in valid),
            "timed": len(times), "sum_ms": sum(times),
            "mean_ms": sum(times) / len(times) if times else None,
        })
    # Equal task sets make integer hit counts directly comparable.
    leaders = []
    if all(r["valid"] == len(tasks) for r in output):
        best = max(r["hits"] for r in output)
        leaders = [r["model"] for r in output if r["hits"] == best]
    return {"planned": len(tasks), "results": output, "leaders": leaders}


def render(report, de):
    words = (["Alle Zeilen", "Gewertet", "Aufwärmen", "Infrastrukturfehler", "Fehlend",
              "Zeitwerte", "Mittelwert", "Beste Trefferzahl", "Vergleich ausgesetzt", "Abdeckung"] if de else
             ["All rows", "Scored", "Warm-ups", "Infrastructure failures", "Missing",
              "Timings", "Mean", "Most correct", "Comparison withheld", "Coverage"])
    leaders = report["leaders"]
    lines = [words[7] + " · " + ", ".join(leaders) if leaders else words[8]]
    for r in report["results"]:
        mean = "—" if r["mean_ms"] is None else f"{r['mean_ms']:.2f} ms"
        lines.extend([f"\n{r['model']} · {words[0]} {r['raw_hits']}/{r['raw_count']} · "
                      f"{words[1]} {r['hits']}/{r['valid']} · {words[9]} {r['valid']}/{report['planned']}",
                      f"{words[2]} {r['warmups']} · {words[3]} {', '.join(r['infra']) or '—'} · "
                      f"{words[4]} {', '.join(r['missing']) or '—'}",
                      f"{words[5]} {r['timed']}/{r['valid']} · {words[6]} {mean}"])
    return "\n".join(lines)


def validate(condition, field):
    if not condition:
        raise ValueError(field)


def unique_object(pairs):
    result = dict(pairs)
    validate(len(pairs) == len(result), "JSON")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="JSON example / JSON-Beispiel")
    parser.add_argument("--lang", choices=["en", "de"], default="en", help="Report language / Berichtssprache")
    parser.add_argument("--json", action="store_true", help="Stable data format / Stabiles Datenformat")
    args = parser.parse_args()
    try:
        data = json.loads(args.case.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        report = analyze(data)
    except (OSError, ValueError, RecursionError) as exc:
        label = "Ungültige Eingabe" if args.lang == "de" else "Invalid input"
        field = str(exc) if type(exc) is ValueError else "JSON"
        print(f"{label} ({field})", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2) if args.json else render(report, args.lang == "de"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
