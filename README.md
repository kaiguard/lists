# KaiGuard-Listen

Die offiziellen Term-Listen von KaiGuard im `.ktl`-Format: Begriffe, die
KaiGuard als Beleg für die Erkennung nutzt, maskiert, blockiert oder anmerkt.
Ein Repo, ein Katalog (`index.yaml`), jede Fassung über einen Git-Tag und zwei
Digests gepinnt.

Dieses Repo ist ein Verteilkanal, kein Sammelrepo. Listen anderer nimmt es
nicht auf, weder per Pull Request noch per Issue. Wer eigene Listen braucht,
baut sie im selben Format und teilt sie selbst (siehe
[Eigene Listen bauen](#eigene-listen-bauen)).

## Eine Liste benutzen

```
kaiguard terms fetch \
  https://raw.githubusercontent.com/kaiguard/lists/v1.0.0/lists/kaiguard-surnames.ktl \
  --digest sha256:e13bb213019a42213527383f10c80c3a7c466fa9c07a0303527eac0c3c3a826f \
  --manifest-digest sha256:77618718703d2cf874f31386b7266be2ab6e4a66292d19909f859e0515964aa0
```

URL und Digests stehen pro Liste in [`index.yaml`](index.yaml). Der Tag in der
URL pinnt die Fassung, die Digests pinnen die Bytes: ein verschobener Tag
bricht den Fetch ab, die bisherige Liste bleibt aktiv. Ein späteres
`kaiguard terms fetch` ohne Argument prüft gegen denselben Pin.

## Listen

| Liste | Inhalt | Quelle | Sprachraum | Lizenz | Einträge |
|---|---|---|---|---|---|
| `kaiguard-surnames` | Nachnamen-Gazetteer | Wikidata (CC0), „Frequently Occurring Surnames" des US Census 2010 (Public Domain) | de, en | CC0-1.0 | 594.696 |

`kaiguard-surnames` ist bytegleich mit der in KaiGuard eingebauten Liste
gleichen Namens. Über dieses Repo lässt sie sich ohne neues KaiGuard-Release
aktualisieren: eine geholte Liste ersetzt die eingebaute Fassung im
Listen-Ordner.

Regionale Namenslisten (einzelne Vor-, Nach- oder Ortsnamen eines Landes oder
einer Region) sind der Kern dieses Repos. Sie enthalten keine Daten
bestimmter Personen: jede Zeile trägt genau einen Namen, ohne Ziffern,
E-Mail-Adresse oder zweiten Namen. Die CI prüft das.

## Aufbau

```
index.yaml                       Katalog (Format unten)
lists/<name>.ktl/manifest.yaml   Metadaten
lists/<name>.ktl/terms.tsv       eine Zeile pro Begriff
template/meine-liste.ktl/        Vorlage für eigene Listen
scripts/validate.py              Prüfung, die die CI fährt
scripts/release.py               setzt nach dem Merge die Tags
```

## Eigene Listen bauen

1. `template/meine-liste.ktl` kopieren und in `<name>.ktl` umbenennen
   (`name` im Manifest = Ordnername ohne `.ktl`, nur `a-z`, `0-9` und `-`).
2. `manifest.yaml` ausfüllen: `name`, `version`, `lang`, `license`, `origin`,
   `kind`, `description` (mit Quelle) sind Pflicht.
3. `terms.tsv` befüllen, Spalten unten.
4. Prüfen: `python scripts/validate.py pfad/zu/<name>.ktl` (braucht PyYAML).
   Das prüft das Format so streng wie die CI dieses Repos.

Eine fertige Liste ist ein Ordner mit zwei Dateien. Weitergeben lässt sie sich
auf jedem Weg, den die Beteiligten mögen:

- **als Ordner**: `kaiguard terms import <name>.ktl` liest sie in den eigenen
  Bestand.
- **per URL**: die beiden Dateien auf einen eigenen Webserver (nur https)
  oder in ein eigenes Git-Repo legen, dann
  `kaiguard terms fetch <url-des-ordners> --digest sha256:<hex> --manifest-digest sha256:<hex>`.
  Die Digests sind `sha256sum <name>.ktl/terms.tsv <name>.ktl/manifest.yaml`;
  wer sie mitgibt, bekommt genau diese Bytes oder einen Abbruch.

Herkunft und Lizenz einer eigenen Liste verantwortet, wer sie baut und
weitergibt. Eine Liste mit Kunden- oder Mitarbeiternamen (`origin: own`) ist
personenbezogen und gehört nicht in ein öffentliches Repo.

### Spalten in `terms.tsv`

Tab-getrennt, `#` am Zeilenanfang ist Kommentar.

| Spalte | Regel |
|---|---|
| `term` | Pflicht, NFC, ohne Leerraum am Rand |
| `type` | leer oder ein KaiGuard-Typ: `PERSON`, `ORGANIZATION`, `LOCATION`, `ADDRESS`, `EMAIL_ADDRESS`, `PHONE_NUMBER`, `IBAN_CODE`, `CREDIT_CARD`, `IP_ADDRESS`, `DATE_OF_BIRTH`, `API_KEY`, `PASSWORD`, `CRYPTO`, `CUSTOM_TERM` |
| `action` | leer (Beleg für die Erkennung), `auto_mask`, `block`, `warn` oder `allow` |
| `lang` | leer (dann gilt `lang` des Manifests), `de`, `en` oder `de,en` |
| `match` | leer, `word` oder `substring`. `regex` ist nicht zulässig |
| `score` | vorbehalten, bleibt leer |
| `note` | Freitext, bei `allow` Pflicht (Begründung) |

Die Prüfung ist strenger als KaiGuard selbst: KaiGuard deutet Unbekanntes beim
Laden in die Schutzrichtung um (unbekannte Aktion wird `auto_mask`), hier ist
es ein Fehler. `allow`-Zeilen aus geholten Listen übergeht KaiGuard und meldet
die Zahl; eine Freigabe setzt der Nutzer selbst.

## Regeln für die Listen in diesem Repo

- `origin: synthetic`: Begriffe aus allgemeinen, nicht personenbezogenen
  Quellen (Namenshäufigkeiten, Ortsverzeichnisse, Fachbegriffe).
- Lizenz pro Liste im Manifest und im Katalog, als SPDX-Kennung. Zugelassen
  sind gemeinfreie oder permissive Lizenzen: `CC0-1.0`, `PDDL-1.0`,
  `CC-BY-4.0`, `CDLA-Permissive-2.0`, `DL-DE-BY-2.0`. Keine
  nicht-kommerziellen und keine Share-alike-Lizenzen. Verlangt eine Lizenz
  Namensnennung, steht die Quelle in `description` und in der Tabelle oben.
- Namenszeilen (Typ `PERSON` oder `LOCATION`, oder Zeilen ohne Typ und
  Aktion in Listen der Art `weak-evidence` und `curated`) tragen genau einen
  Namen: keine Ziffern, kein `@`, keine Trenner `, ; / |`, bei Personennamen
  kein Leerraum. Ortsnamen dürfen Leerzeichen haben („Bad Homburg").
- Eine Änderung an einer Liste erhöht `version` im Manifest. Der Katalog
  zeigt dann auf den Tag `<name>-v<version>`; nach dem Merge setzt der
  Release-Workflow diesen Tag. Bestehende Tags werden nie verschoben, die CI
  prüft, dass jeder Tag die Bytes trägt, die der Katalog nennt. Die erste
  Fassung `kaiguard-surnames` 1.0.0 trägt noch den Tag `v1.0.0` aus der Zeit
  vor diesem Schema.

## Fehler melden, Liste zurückrufen

Ein falscher Eintrag, eine Liste mit personenbezogenen Daten oder eine
Lizenzfrage: bitte als [Issue](https://github.com/kaiguard/lists/issues)
melden. Eine fehlerhafte Fassung ersetzt eine neue Version mit eigenem Tag;
der Katalog zeigt danach auf sie, und `kaiguard terms fetch` holt sie bei
jedem, der die Liste aus dem Katalog bezieht.

## index.yaml

```yaml
schema: 1
lists:
  - name: kaiguard-surnames          # = manifest.name = Ordnername ohne .ktl
    description: ...                 # = manifest.description
    version: 1.0.0                   # = manifest.version
    tag: v1.0.0                      # Git-Tag dieses Repos, sonst <name>-v<version>
    path: lists/kaiguard-surnames.ktl
    source: https://raw.githubusercontent.com/kaiguard/lists/v1.0.0/lists/kaiguard-surnames.ktl
    digest: sha256:<hex>             # sha256 der Bytes von terms.tsv
    manifest_digest: sha256:<hex>    # sha256 der Bytes von manifest.yaml
    terms: 594696                    # Zeilen ohne Kommentare und Leerzeilen
    lang: [de, en]                   # = manifest.lang
    license: CC0-1.0                 # = manifest.license
    origin: synthetic                # = manifest.origin
    kind: weak-evidence              # = manifest.kind
```

Die CI prüft, dass jeder Eintrag zu seinem Ordner passt und jeder Ordner unter
`lists/` einen Eintrag hat. Stimmt ein Digest nicht, nennt die Fehlermeldung
den richtigen Wert.

## Haftung

Die Listen verbessern die Erkennung, sie garantieren sie nicht. KaiGuard
sagt nicht zu, dass jeder Name oder jedes personenbezogene Datum erkannt wird,
und übernimmt keine Gewähr für Vollständigkeit und Richtigkeit der Listen.

## Lizenz

Das Repo selbst (Katalog, Vorlage, Skripte, Texte) steht unter
[CC0-1.0](LICENSE). Jede Liste nennt ihre eigene Lizenz im Manifest und im
Katalog.
