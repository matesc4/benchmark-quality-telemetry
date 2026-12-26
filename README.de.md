**[Demo öffnen](https://matesc4.github.io/github-showcase/projects/benchmark-quality-telemetry/index.html?lang=de)** · [Kernlogik](quality.py) · [Tests](test_quality.py) · **Deutsch** · [English](README.md)

# Benchmark Quality & Telemetry

*Eigenes Testprojekt · [Offline-Datei](index.html?lang=de) nach dem Herunterladen lokal öffnen.*

Im synthetischen Beispiel zeigt die Übersicht B mit **5/6 Treffern** vorn. Ohne Aufwärmrunden führt A mit **4/4 gegenüber 3/4**. Das Werkzeug trennt Antwortqualität, Aufgabenabdeckung und Zeitmessung. So lässt sich begründen, wann ein Vergleich aussagekräftig ist.

![Nach Ausschluss von je zwei Aufwärmrunden führt A statt B.](preview.de.svg)

## Lokale Messung mit einer Lücke

**Count braucht 1, 3 und 4 ms, Lines 10, 24 und 38 ms** für die ersten drei Aufgaben. Unter **Lokale Messung** fehlt in der [Demokopie](examples/local.json) absichtlich T4 für Count. Die kürzeren Zeiten belegen keinen vollständigen Vergleich. Im [vollständigen Lauf](evidence/full.json) zählen beide Verfahren alle vier Aufgaben korrekt. Die Rangfolge bewertet ausschließlich die Trefferzahl.

[Messskript](measure.py) · [Rohdaten in Nanosekunden und Umgebung](evidence/raw.json) · CPython 3.13.14, Windows 11, AMD64. Nach 10.000 Zeilen zum Aufwärmen folgen 40.000 bis 160.000 erzeugte Logzeilen in Schritten von 40.000. Jede zehnte beginnt mit `ERROR `. Count sucht das feste Muster im gesamten Puffer, Lines prüft jedes Zeilenpräfix. Nur bei diesem Eingabeformat sind beide gleichwertig. Pro Aufgabe misst `perf_counter_ns` fünf Zählungen zusammen, ohne Datenerzeugung. Die Reihenfolge wechselt. Millisekunden sind gerundet.

```sh
python measure.py neuer-lauf
python quality.py neuer-lauf/local.json --lang de
python quality.py neuer-lauf/full.json --lang de
```

## Offline ausprobieren

Lade das Projekt herunter und entpacke es. Öffne [index.html](index.html) lokal in einem aktuellen Browser. GitHub zeigt den Quelltext. Wähle **DE**. Wähle **Aufwärmen** und wechsle zwischen **Alle Zeilen** und **Geprüft**. Unter **Alle Zeilen prüfen** erkennst du, warum die Führung wechselt. Wähle danach **Ausfall**. A hat drei Treffer bei drei gültigen Messungen. Für einen Vergleich mit B muss T2 wiederholt werden.

## Ergebnisse reproduzieren

Im Projektordner genügt Python ab 3.10 mit der Standardbibliothek. Verwende unter Linux bei Bedarf `python3`.

```sh
python quality.py examples/warmup.json --lang de
python quality.py examples/warmup.json --json
python -m unittest discover -v
```

Textausgabe mit `--lang de` oder `--lang en`. Die JSON-Schlüssel bleiben gleich. Exitcode 0 steht für eine abgeschlossene Analyse, auch bei einer offenen Entscheidung. Ungültige Eingaben liefern 2.

| Beispiel | Erwartetes Ergebnis |
|---|---|
| [local](examples/local.json) | T4 fehlt in der Kopie. Keine Rangfolge. |
| [warmup](examples/warmup.json) | Nach Ausschluss von je zwei Aufwärmrunden führt A statt B. |
| [outage](examples/outage.json) | Für A fehlt bei T2 ein verwertbares Ergebnis. Die Rangfolge bleibt offen. |
| [missing](examples/missing.json) | A erreicht 2/2, aber T3 und T4 fehlen ganz. Keine Rangfolge. |
| [telemetry](examples/telemetry.json) | Beide erreichen 3/4. A hat drei Zeitwerte einschließlich 0 ms. Der Mittelwert liegt bei 70 ms. |
| [complete](examples/complete.json) | Beide decken 4/4 Aufgaben ab. A führt mit vier richtigen Antworten gegenüber drei. |

## Entscheidungsregeln

1. Der Plan legt für jedes Modell dieselben Aufgaben fest. Je Modell und Aufgabe ist nur eine Messzeile erlaubt. Bei einer Wiederholung ersetzt die neue Zeile den fehlerhaften Versuch in einer neuen Eingabe.
2. Werte nur richtige und falsche Antworten der Messphase. Schließe Aufwärmrunden und Infrastrukturfehler aus. Weise ganz fehlende Aufgaben getrennt aus.
3. Vergleiche die Trefferzahlen erst, wenn für jedes Modell jede Aufgabe gültig gemessen wurde. Gleichstände bleiben erhalten. Die ungefilterte Ansicht teilt zur Veranschaulichung alle richtigen Zeilen durch alle protokollierten Zeilen.
4. Bilde den arithmetischen Mittelwert aus den vorhandenen Zeiten gewerteter Antworten, auch bei falschen Antworten und Nullwerten. Fehlende Zeiten ändern die Antwortwertung nicht. Ohne Zeitwerte bleibt der Mittelwert leer. Es gibt keine Geschwindigkeitsrangliste.

Im Zeitbeispiel hat A die Werte 0, null, 110 und 100 ms. Aus 210 geteilt durch drei ergeben sich 70 ms. Wer die fehlende Messung als null Millisekunden einsetzt, erhält fälschlich 52,5 ms.

## Eigene Eingaben

Deklariere je 1–100 eindeutige Kennungen in `models` und `tasks`. Bis zu 20000 Zeilen in `records` enthalten jeweils `model`, `task`, `phase` (warmup oder measure), `status` (correct, wrong oder infra_error) und `ms` (null oder eine ganze Zahl von 0 bis 86400000). Aufwärmaufgaben dürfen eigene Kennungen haben. Messaufgaben müssen im Plan stehen.

Kennungen folgen `[A-Za-z][A-Za-z0-9_-]{0,23}`. Verwende für eigene UTF-8-JSON-Dateien die Kommandozeile. Die Seite enthält feste Beispiele und liest keine Dateien ein.

## Grenzen

Nur das Logbeispiel verwendet lokal gemessene Zeiten. Die übrigen fünf Fälle sind synthetisch. Einzelne Läufe schwanken. Die Messung erlaubt keine Rückschlüsse auf Modellleistung oder statistische Signifikanz.

[GitHub Actions](https://github.com/matesc4/benchmark-quality-telemetry/actions/workflows/ci.yml) vergleicht für jeden Fall und beide Sprachen den JSON-Bericht der CLI mit der Browserauswertung und prüft die sichtbaren Ergebnisse. Für den separaten [Browsertest](browser_checks.py) nach der Installation von `playwright==1.55.0` zuerst `python -m playwright install chromium`, dann `python browser_checks.py` ausführen.

## Ergänzende Arbeitsprobe

[Modellvergleich nach 101 Antworten fortsetzen](https://github.com/matesc4/github-showcase/blob/main/operations/benchmark/README.de.md). Die separate SQLite-Übung prüft vor dem Ergänzen die ursprünglichen Datensätze. Antworten und Zeitwerte sind synthetisch.
