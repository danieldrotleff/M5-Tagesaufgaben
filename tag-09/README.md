# Tag 9: Bereinigung des April-Exports

## Start

python clean_bestellungen.py

## Umgebung

pandas==3.1.1

## Ergebnis der Bereinigung

- Rohdaten: 80 Zeilen
- Bereinigte Daten: 71 Zeilen
- Entfernte Duplikate: 6
- Entfernte Bestellungen außerhalb April: 3
- Berichtszeitraum: 01.04.2026 bis 30.04.2026
- Umsatz vorher: 11.861,20 EUR
- Umsatz nachher: 10.602,60 EUR
- Alle Assert-Prüfungen erfolgreich

## Von-Null-Test

Lauf 1: 1d3e20890971bb62cdc2acf7a88e0cadf50524c6868c186115993d0fe9a31e47

Lauf 2: 1d3e20890971bb62cdc2acf7a88e0cadf50524c6868c186115993d0fe9a31e47

- Beide Prüfsummen gleich: True
- Rohdatei unverändert: True

## Fazit

Das Bereinigungsskript wurde zweimal in einem frischen
Testverzeichnis als eigenständiges Programm ausgeführt.
Zwischen den Läufen wurde der Ausgabeordner gelöscht.

Beide Läufe erzeugten eine byte-identische Ausgabedatei.
Die ursprüngliche Rohdatei blieb unverändert.

Die Reproduzierbarkeit wurde unter der verwendeten
Python- und Pandas-Umgebung erfolgreich nachgewiesen.
