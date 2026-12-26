**[Open demo](https://matesc4.github.io/github-showcase/projects/benchmark-quality-telemetry/index.html?lang=en)** · [Core logic](quality.py) · [Tests](test_quality.py) · **English** · [Deutsch](README.de.md)

# Benchmark Quality & Telemetry

*Personal lab · Download the project and open the [offline file](index.html?lang=en) locally.*

In the synthetic example a dashboard puts B ahead with **5/6 correct**. After excluding warm-ups, A leads **4/4 to 3/4**. This audit separates model quality, task coverage and timing data so you can explain when a comparison is justified.

![Removing two warm-ups per model changes the lead from B to A.](preview.svg)

## Local run with a gap

**Count takes 1, 3 and 4 ms versus 10, 24 and 38 ms for Lines** on the first three tasks. Choose **Local run** to inspect the [demo copy](examples/local.json) with Count T4 deliberately omitted. The shorter times cannot establish a full comparison. In the [complete run](evidence/full.json), both methods count all four tasks correctly. Only accuracy determines the ranking.

[Measurement script](measure.py) · [Raw nanoseconds and environment](evidence/raw.json) · CPython 3.13.14, Windows 11, AMD64. After a 10,000-line warm-up, input grows from 40,000 to 160,000 generated log lines in steps of 40,000. Every tenth line starts with `ERROR `. Count searches the whole buffer for that token. Lines checks each line prefix. They agree by construction for this format. Each `perf_counter_ns` interval covers five counts together, excluding input generation. Method order alternates. Milliseconds are rounded.

```sh
python measure.py new-run
python quality.py new-run/local.json --lang en
python quality.py new-run/full.json --lang en
```

## Try it offline

Download and extract the project. Open [index.html](index.html) locally in a modern browser. GitHub displays the source. Select **EN**. Choose **Warm-up** and switch between **All rows** and **Audited**. Open **Inspect all rows** to trace the reversal. Then choose **Outage**. A has three correct answers from three valid trials, but T2 must be rerun before comparing A and B.

## Reproduce the results

From this directory, use Python 3.10+ with the standard library. On Linux, use `python3` if needed.

```sh
python quality.py examples/warmup.json --lang en
python quality.py examples/warmup.json --json
python -m unittest discover -v
```

Use `--lang en` or `--lang de` for text. JSON keys are stable. Exit code 0 means the analysis completed, including withheld decisions. Invalid input returns 2.

| Example | Expected result |
|---|---|
| [local](examples/local.json) | T4 is missing in the copy. No ranking. |
| [warmup](examples/warmup.json) | Removing two warm-ups per model changes the lead from B to A. |
| [outage](examples/outage.json) | A lacks a usable result for T2. Withhold the ranking. |
| [missing](examples/missing.json) | A scores 2/2 but has no records for T3 and T4. No ranking. |
| [telemetry](examples/telemetry.json) | Both score 3/4. A has three timings including 0 ms. Its mean is 70 ms. |
| [complete](examples/complete.json) | Both cover 4/4 tasks. A leads with four correct answers against three. |

## Decision rules

1. The plan declares the same tasks for every model. Only one measured row per model and task is allowed. A repeated trial must replace the failed row in a fresh input.
2. Count only measured correct and wrong answers. Exclude warm-ups and infrastructure failures. Report missing tasks separately.
3. Compare hit counts only after every model has a valid result for every task. Keep ties. The unfiltered view deliberately divides all correct rows by all logged rows to illustrate bias.
4. Compute the arithmetic mean from available timings of scored trials, including wrong answers and zero. A missing time does not cancel a valid answer. No observed times means a null mean. No speed ranking is produced.

In the telemetry case, A reports 0, null, 110 and 100 ms. Dividing 210 by three gives 70 ms. Treating the missing sample as zero would give 52.5 ms.

## Custom inputs

Declare 1–100 distinct IDs each in `models` and `tasks`. Supply up to 20000 rows in `records`. Each has `model`, `task`, `phase` (warmup or measure), `status` (correct, wrong or infra_error) and `ms` (null or an integer from 0 to 86400000). Warm-up tasks may use separate IDs. Measured tasks must be in the plan.

IDs match `[A-Za-z][A-Za-z0-9_-]{0,23}`. Use the CLI for custom UTF-8 JSON. The page contains fixed examples and reads no files.

## Scope

Only the log example uses local timings. The other five cases are synthetic. Individual runs vary. These measurements cannot establish model performance or statistical significance.

[GitHub Actions](https://github.com/matesc4/benchmark-quality-telemetry/actions/workflows/ci.yml) compares the CLI JSON report with the browser calculation for each case in both languages and checks the visible results. For the separate [browser test](browser_checks.py), install `playwright==1.55.0`, then run `python -m playwright install chromium` and `python browser_checks.py`.

## Related lab

[Resume a benchmark after 101 responses](https://github.com/matesc4/github-showcase/blob/main/operations/benchmark/README.md). This separate SQLite exercise checks the original records before filling gaps. It uses synthetic responses and times.
