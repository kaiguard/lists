# KaiGuard-Listen

Community-Term-Listen für KaiGuard im `.ktl`-Format:
Begriffe, die KaiGuard als Beleg für die Erkennung nutzt, maskiert, blockiert
oder anmerkt. Ein Sammelrepo, ein Katalog (`index.yaml`), jede Fassung über
einen Git-Tag und zwei Digests gepinnt.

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

| Liste | Inhalt | Sprachraum | Lizenz | Einträge |
|---|---|---|---|---|
| `kaiguard-surnames` | Nachnamen-Gazetteer, erzeugt aus Wikidata (CC0) und den „Frequently Occurring Surnames" des US Census 2010 (Public Domain) | de, en | CC0-1.0 | 594.696 |

`kaiguard-surnames` ist bytegleich mit der in KaiGuard eingebauten Liste
gleichen Namens. Über dieses Repo lässt sie sich ohne neues KaiGuard-Release
aktualisieren: eine geholte Liste ersetzt die eingebaute Fassung im
Listen-Ordner.

## Aufbau

```
index.yaml                       Katalog (Format unten)
lists/<name>.ktl/manifest.yaml   Metadaten
lists/<name>.ktl/terms.tsv       eine Zeile pro Begriff
template/meine-liste.ktl/        Vorlage für neue Listen
scripts/validate.py              Prüfung, die die CI fährt
```

Spalten von `terms.tsv` (Tab-getrennt, `#` am Zeilenanfang ist Kommentar):
`term`, `type`, `action`, `lang`, `match`, `score`, `note`. Die Bedeutung jeder
Spalte steht in [CONTRIBUTING.md](CONTRIBUTING.md).

## index.yaml

```yaml
schema: 1
lists:
  - name: kaiguard-surnames          # = manifest.name = Ordnername ohne .ktl
    description: ...                 # = manifest.description
    version: 1.0.0                   # = manifest.version
    tag: v1.0.0                      # Git-Tag dieses Repos mit dieser Fassung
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
`lists/` einen Eintrag hat.

## Lizenz

Das Repo selbst (Katalog, Vorlage, Skripte, Texte) steht unter
[CC0-1.0](LICENSE). Jede Liste nennt ihre Lizenz im Manifest und im Katalog;
zugelassen sind CC0-1.0 und PDDL-1.0.
