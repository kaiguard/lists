# Beiträge

Eine Liste in diesem Repo läuft bei anderen Leuten durch jeden Prompt. Eine
schlechte Liste kostet dort keine Werbung wie bei Pi-hole, sondern
personenbezogene Daten. Deshalb sind die Regeln strenger als bei einer
gewöhnlichen Blockliste.

## Ablauf

1. `template/meine-liste.ktl` nach `lists/<name>.ktl` kopieren.
2. `manifest.yaml` ausfüllen, `terms.tsv` befüllen.
3. Eintrag in `index.yaml` ergänzen (Digests: `sha256sum lists/<name>.ktl/*`).
4. `python scripts/validate.py` lokal laufen lassen.
5. Pull Request. Nach dem Merge setzt ein Maintainer den Tag aus `index.yaml`.

Eine Änderung an einer bestehenden Liste erhöht `version` im Manifest und
bekommt einen neuen Tag; der Katalog-Eintrag zeigt danach auf den neuen Tag.
Bestehende Tags werden nie verschoben.

## Herkunft (`origin`) ist Pflicht

- **Öffentlich zulässig ist nur `origin: synthetic`**: Begriffe, die aus
  allgemeinen, nicht personenbezogenen Quellen stammen (Namenshäufigkeiten,
  Fachbegriffe, generierte Daten).
- `own` (eigene Kunden-, Projekt- oder Mitarbeiternamen) und `public-record`
  (Daten aus Registern über reale Personen oder Firmen) gehören nicht in ein
  öffentliches Repo. Die CI lehnt beide ab.
- **Keine personenbezogenen Daten realer Privatpersonen.** Auch keine
  Kombinationen aus Vor- und Nachname, E-Mail-Adressen, Telefonnummern oder
  Anschriften. Einzelne Vor- oder Nachnamen aus Häufigkeitsstatistiken sind
  in Ordnung, eine Liste „Mitarbeiter der Firma X" nicht.
- `description` nennt die Quelle(n) so, dass jemand anderes sie nachprüfen
  kann. Im Pull Request bitte die Quelle verlinken und beschreiben, wie die
  Liste erzeugt wurde.

## Lizenz

- Zugelassen sind **CC0-1.0** und **PDDL-1.0**: Lizenzen ohne Bedingungen, die
  ein Nutzer beim Laden erfüllen müsste.
- Die Quelle muss selbst eine klare, damit verträgliche Lizenz haben (CC0,
  Public Domain, eigene Arbeit). Daten mit Namensnennungs- oder
  Share-alike-Pflicht (CC-BY, CC-BY-SA, ODbL) und Daten ohne erkennbare Lizenz
  werden nicht aufgenommen.
- Wer beiträgt, bestätigt mit dem Pull Request, die Rechte an den Daten zu
  haben oder dass die Quelle die Veröffentlichung unter der genannten Lizenz
  erlaubt.

## Spalten in `terms.tsv`

| Spalte | Regel |
|---|---|
| `term` | Pflicht, NFC, ohne Leerraum am Rand |
| `type` | leer oder ein KaiGuard-Typ: `PERSON`, `ORGANIZATION`, `LOCATION`, `ADDRESS`, `EMAIL_ADDRESS`, `PHONE_NUMBER`, `IBAN_CODE`, `CREDIT_CARD`, `IP_ADDRESS`, `DATE_OF_BIRTH`, `API_KEY`, `PASSWORD`, `CRYPTO`, `CUSTOM_TERM` |
| `action` | leer (Beleg für die Erkennung), `auto_mask`, `block`, `warn` oder `allow` (siehe unten) |
| `lang` | leer (dann gilt `lang` des Manifests), `de`, `en` oder `de,en` |
| `match` | leer, `word` oder `substring`. `regex` ist nicht zulässig |
| `score` | vorbehalten, bleibt leer |
| `note` | Freitext, bei `allow` Pflicht |

Die CI ist strenger als KaiGuard selbst: KaiGuard deutet Unbekanntes beim
Laden in die Schutzrichtung um (unbekannte Aktion wird `auto_mask`), hier ist
es ein Fehler.

## `allow`-Zeilen

Eine `allow`-Zeile würde die Erkennung für einen Begriff abschalten. Sie wird
nur mit Begründung in `note` aufgenommen (welcher Fehlalarm, warum kein
personenbezogenes Datum). Beim Nutzer wirkt sie nicht von selbst: KaiGuard
übergeht `allow` aus geholten Listen und meldet die Zahl. Ein Opt-in pro Liste
(`allow_from_remote: true`) ist geplant und liegt dann beim Nutzer, nie bei
der Liste.

## Geheimnisse

Die CI lässt gitleaks über die ganze Historie laufen. Ein Treffer blockiert den
Merge, auch wenn er ein Fehlalarm ist; dann bitte im Pull Request erklären.
