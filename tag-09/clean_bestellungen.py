"""Bereinigung des April-Exports.

Aufruf:   python clean_bestellungen.py
Liest:    data/raw/bestellungen_april_roh.csv (nur lesen)
Schreibt: data/clean/bestellungen_april_clean.csv
"""

import hashlib
from pathlib import Path

import pandas as pd


# 1 · Parameter oben: alles Feste hat einen Namen

RAW = Path("data/raw/bestellungen_april_roh.csv")
CLEAN = Path("data/clean/bestellungen_april_clean.csv")

ZEITRAUM_VON = pd.Timestamp("2026-04-01")
ZEITRAUM_BIS = pd.Timestamp("2026-04-30")


# 2 · Eine Funktion mit Belegen (Befund -> Regel -> Beleg)

def bereinige(roh):
    df = roh.copy()

    # Befunde prüfen, bevor die Daten verändert werden

    # Befund 1: Vollständig doppelte Zeilen
    assert df.duplicated().sum() == 6

    # Befund 2: Datumswerte im deutschen Format
    assert df["datum"].str.match(
        r"\d{2}\.\d{2}\.\d{4}", na=False
    ).sum() == 17

    # Befund 3: Bestellungen außerhalb April 2026
    iso = pd.to_datetime(
        df["datum"], format="%Y-%m-%d", errors="coerce"
    )
    de = pd.to_datetime(
        df["datum"], format="%d.%m.%Y", errors="coerce"
    )
    datum_parsed = iso.fillna(de)

    assert datum_parsed.notna().all()

    assert (
        (datum_parsed < ZEITRAUM_VON) |
        (datum_parsed > ZEITRAUM_BIS)
    ).sum() == 3

    # Befund 4: Preise mit Dezimalkomma
    assert df["preis_eur"].str.contains(
        ",", na=False
    ).sum() == 23

    # Befund 5: Rabatte mit Prozentzeichen
    assert df["rabatt_pct"].str.contains(
        "%", na=False
    ).sum() == 9

    # Befund 6: Unterschiedliche Länderschreibweisen
    assert df["land"].nunique() == 5

    # Befund 7: Fehlende E-Mail-Adressen
    assert df["kunde_email"].isna().sum() == 4


    # Regel 1: Vollständige Duplikate entfernen
    df = df.drop_duplicates().copy()

    assert df.duplicated().sum() == 0
    assert len(df) == 74

    # Regel 2: Datumsformate vereinheitlichen
    iso = pd.to_datetime(
        df["datum"], format="%Y-%m-%d", errors="coerce"
    )
    de = pd.to_datetime(
        df["datum"], format="%d.%m.%Y", errors="coerce"
    )
    df["datum_parsed"] = iso.fillna(de)

    assert df["datum_parsed"].notna().all()

    # Regel 3: Nur April 2026 behalten
    df = df[df["datum_parsed"].between(
        ZEITRAUM_VON, ZEITRAUM_BIS
    )].copy()

    assert len(df) == 71

    # Regel 4: Preise numerisch konvertieren
    df["preis_eur"] = (
        df["preis_eur"]
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    # Regel 5: Rabatte numerisch konvertieren
    df["rabatt_pct"] = (
        df["rabatt_pct"]
        .str.replace("%", "", regex=False)
        .astype(float)
    )

    # Regel 6: Länderbezeichnungen vereinheitlichen
    mapping = {
        "DE": "DE",
        "de": "DE",
        "Deutschland": "DE",
        "AT": "AT",
        "Österreich": "AT"
    }

    df["land"] = df["land"].map(mapping)

    assert df["land"].isin(["DE", "AT"]).all()

    # Regel 7: Fehlende E-Mail-Adressen beibehalten
    # Keine Veränderung der Spalte kunde_email.

    # Eindeutige und reproduzierbare Sortierung
    assert df["bestell_id"].is_unique

    df = df.sort_values("bestell_id").reset_index(drop=True)

    assert df["bestell_id"].is_monotonic_increasing

    return df


# 3 · main(): raw lesen -> clean schreiben
#     -> Beleg und Prüfsumme drucken

def main():
    roh = pd.read_csv(RAW)
    df = bereinige(roh)

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False, lineterminator="\n")

    print("Zeilen:", len(roh), "->", len(df))

    # Vorher-Nachher-Block

    # Zeitraum der Rohdaten ermitteln
    iso = pd.to_datetime(
        roh["datum"], format="%Y-%m-%d", errors="coerce"
    )
    de = pd.to_datetime(
        roh["datum"], format="%d.%m.%Y", errors="coerce"
    )
    datum_roh = iso.fillna(de)

    print("\nZeitraum vorher:")
    print(datum_roh.min().date(), "bis", datum_roh.max().date())

    print("\nZeitraum nachher:")
    print(df["datum_parsed"].min().date(), "bis",
          df["datum_parsed"].max().date())

    # Umsatzsumme der Rohdaten berechnen
    preis_roh = (
        roh["preis_eur"]
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    umsatz_vorher = (roh["menge"] * preis_roh).sum()
    umsatz_nachher = (df["menge"] * df["preis_eur"]).sum()

    print("\nUmsatz vorher:", round(umsatz_vorher, 2), "EUR")
    print("Umsatz nachher:", round(umsatz_nachher, 2), "EUR")

    # Länderverteilung
    print("\nLänderverteilung vorher:")
    print(roh["land"].value_counts().sort_index())

    print("\nLänderverteilung nachher:")
    print(df["land"].value_counts().sort_index())

    # Prüfsumme der bereinigten Datei
    print("\nSHA-256:",
          hashlib.sha256(CLEAN.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
