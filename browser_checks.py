"""Compare the shipped page and CLI. Requires Playwright and Chromium."""
import json
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
MODES = ("scores",)
SCRIPT = "quality.py"


def verify(page, report, lang):
    leaders = report["leaders"]
    de = lang == "de"
    if not leaders:
        expected = "Vergleich ausgesetzt" if de else "Comparison withheld"
    elif len(leaders) > 1:
        expected = "Gleichstand" if de else "Tie"
    else:
        expected = ("Beste Trefferzahl" if de else "Most correct") + " · " + leaders[0]
    for step in (0, 1):
        page.locator(f'button[data-value="{step}"]').click()
        title = ("Ungefiltert · keine Rangfolge" if de else "Unfiltered · no ranking") if step else expected
        assert page.locator(".big").inner_text() == title
        scores = page.locator(".score b").all_text_contents()
        hits, total = ("raw_hits", "raw_count") if step else ("hits", "valid")
        assert scores == [f'{r["model"]} · {r[hits]} / {r[total]} ' + ("richtig" if de else "correct")
                          for r in report["results"]]


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        for lang in ("de", "en"):
            page = browser.new_page(viewport={"width": 390 if lang == "de" else 1280, "height": 844})
            page.goto((ROOT / "index.html").as_uri() + "?lang=" + lang)
            # Observe the actual report used by render(), including the selected mode.
            page.evaluate("""() => {
                const original = window.analyze;
                window.analyze = (...args) => window.report = original(...args);
            }""")
            paths = sorted((ROOT / "examples").glob("*.json"))
            assert paths and page.locator("#cases button").count() == len(paths)
            for path in paths:
                for mode in MODES:
                    print(lang, path.stem, mode, flush=True)
                    page.locator(f'button[data-value="{path.stem}"]').click()
                    cmd = [sys.executable, "-B", str(ROOT / SCRIPT), str(path), "--json", "--lang", lang]
                    expected = json.loads(subprocess.check_output(cmd, timeout=10))
                    assert page.evaluate("window.report") == expected
                    verify(page, expected, lang)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.close()
        browser.close()


if __name__ == "__main__":
    run()
