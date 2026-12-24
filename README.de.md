**Deutsch** · [English](README.md)

# Benchmark Quality & Telemetry

Die Übersicht zeigt B mit **5/6 Treffern** vorn. Ohne Aufwärmrunden führt A mit **4/4 gegenüber 3/4**. Das Werkzeug trennt Antwortqualität, Aufgabenabdeckung und Zeitmessung. So lässt sich begründen, wann ein Vergleich aussagekräftig ist.

![Nach Ausschluss von je zwei Aufwärmrunden führt A statt B.](preview.de.svg)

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

Alle Zeilen sind erfunden. Es werden keine Modelle aufgerufen und keine Messdaten erhoben. Vier Aufgaben illustrieren die Regeln. Daraus lassen sich weder statistische Signifikanz noch reale Modellleistung ableiten.
