#!/usr/bin/env python3
"""Prüft jede .ktl im Repo und den Katalog index.yaml.

Strenger als der Loader in KaiGuard: der Loader kippt Unbekanntes in die
Schutzrichtung (unbekanntes action -> auto_mask, regex -> word), hier ist
Unbekanntes ein Fehler. Eine Liste, die erst beim Nutzer umgedeutet wird,
soll gar nicht erst in den Katalog.

Aufruf: python scripts/validate.py   (Exit 1 bei jedem Fehler)
Abhängigkeit: PyYAML.
"""

from __future__ import annotations

import csv
import hashlib
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/kaiguard/lists"

COLUMNS = ("term", "type", "action", "lang", "match", "score", "note")
# Spiegel von kaiguard.config (_VALID_DENY_TYPES, _VALID_DENY_ACTIONS,
# _VALID_TERM_LANGS) und ktl._POLICY_MATCHES. "allow" ist zusätzlich
# zulässig, braucht aber eine Begründung in note.
TYPES = {
    "ADDRESS", "API_KEY", "CREDIT_CARD", "CRYPTO", "CUSTOM_TERM", "DATE_OF_BIRTH",
    "EMAIL_ADDRESS", "IBAN_CODE", "IP_ADDRESS", "LOCATION", "ORGANIZATION",
    "PASSWORD", "PERSON", "PHONE_NUMBER",
}
ACTIONS = {"auto_mask", "block", "warn", "allow"}
LANGS = {"de", "en"}
MATCHES = {"word", "substring"}
KINDS = {"weak-evidence", "curated", "fp-suppression"}
# Nur Quellen ohne Bedingungen, die ein Nutzer beim Laden erfüllen müsste.
LICENSES = {"CC0-1.0", "PDDL-1.0"}
# own und public-record sind laut KaiGuard-Regel nicht öffentlich teilbar.
ORIGINS = {"synthetic"}
INDEX_FIELDS = (
    "name", "description", "version", "tag", "path", "source", "digest",
    "manifest_digest", "terms", "lang", "license", "origin", "kind",
)

fehler: list[str] = []


def fail(msg: str) -> None:
    fehler.append(msg)


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def langs(raw) -> list[str]:
    if isinstance(raw, str):
        return [s.strip() for s in raw.split(",") if s.strip()]
    if isinstance(raw, list):
        return [str(s).strip() for s in raw]
    return []


def check_manifest(dir_: Path, *, template: bool) -> dict:
    try:
        m = yaml.safe_load((dir_ / "manifest.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        fail(f"{dir_}: manifest.yaml: {exc}")
        return {}
    if not isinstance(m, dict):
        fail(f"{dir_}: manifest.yaml ist kein Mapping")
        return {}
    for key in ("name", "version", "lang", "license", "origin", "kind", "description"):
        if not m.get(key):
            fail(f"{dir_}: manifest.yaml ohne '{key}'")
    if not template and m.get("name") and f"{m['name']}.ktl" != dir_.name:
        fail(f"{dir_}: name '{m['name']}' passt nicht zum Ordner")
    if m.get("lang") and not set(langs(m["lang"])) <= LANGS:
        fail(f"{dir_}: lang {m['lang']!r}, zulässig: de, en")
    if not template:
        if m.get("license") and m["license"] not in LICENSES:
            fail(f"{dir_}: license {m['license']!r}, zulässig: {', '.join(sorted(LICENSES))}")
        if m.get("origin") and m["origin"] not in ORIGINS:
            fail(f"{dir_}: origin {m['origin']!r}, öffentlich zulässig: synthetic")
    if m.get("kind") and m["kind"] not in KINDS:
        fail(f"{dir_}: kind {m['kind']!r}, zulässig: {', '.join(sorted(KINDS))}")
    return m


def check_terms(dir_: Path, *, template: bool) -> int:
    path = dir_ / "terms.tsv"
    try:
        raw = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        fail(f"{path}: {exc}")
        return 0
    if raw.startswith("\ufeff"):
        fail(f"{path}: BOM am Anfang")
    zahl = 0
    seen: set[tuple[str, str]] = set()
    for lineno, line in enumerate(raw.splitlines(), start=1):
        if not line or line.startswith("#"):
            continue
        zahl += 1
        cells = next(csv.reader([line], delimiter="\t"))
        if len(cells) > len(COLUMNS):
            fail(f"{path}:{lineno}: {len(cells)} Spalten, höchstens {len(COLUMNS)}")
            continue
        row = dict(zip(COLUMNS, cells + [""] * (len(COLUMNS) - len(cells))))
        term = row["term"]
        if not term.strip():
            fail(f"{path}:{lineno}: leerer term")
            continue
        if term != term.strip():
            fail(f"{path}:{lineno}: Leerraum am Rand von {term!r}")
        if unicodedata.normalize("NFC", term) != term:
            fail(f"{path}:{lineno}: {term!r} ist nicht NFC")
        if row["type"] and row["type"] not in TYPES:
            fail(f"{path}:{lineno}: type {row['type']!r} unbekannt")
        if row["action"] and row["action"] not in ACTIONS:
            fail(f"{path}:{lineno}: action {row['action']!r} unbekannt")
        if row["action"] == "allow" and not row["note"].strip():
            fail(f"{path}:{lineno}: allow ohne Begründung in note")
        if row["lang"] and not set(langs(row["lang"])) <= LANGS:
            fail(f"{path}:{lineno}: lang {row['lang']!r}, zulässig: de, en")
        if row["match"] and row["match"] not in MATCHES:
            fail(f"{path}:{lineno}: match {row['match']!r}, zulässig: word, substring")
        if row["score"]:
            fail(f"{path}:{lineno}: score ist vorbehalten und bleibt leer")
        key = (term, row["type"])
        if key in seen:
            fail(f"{path}:{lineno}: {term!r} doppelt")
        seen.add(key)
    if not zahl and not template:
        fail(f"{path}: keine Einträge (eine leere Liste ist eine Abschaltung)")
    return zahl


def main() -> int:
    for dir_ in sorted((ROOT / "template").glob("*.ktl")):
        check_manifest(dir_, template=True)
        check_terms(dir_, template=True)

    listen = {}
    for dir_ in sorted((ROOT / "lists").glob("*.ktl")):
        m = check_manifest(dir_, template=False)
        listen[dir_.relative_to(ROOT).as_posix()] = (dir_, m, check_terms(dir_, template=False))
    for stray in sorted((ROOT / "lists").iterdir()):
        if not (stray.is_dir() and stray.name.endswith(".ktl")):
            fail(f"{stray}: in lists/ liegen nur .ktl-Ordner")
        else:
            extra = {p.name for p in stray.iterdir()} - {"manifest.yaml", "terms.tsv", "CHANGELOG.md"}
            if extra:
                fail(f"{stray}: unerwartete Dateien {sorted(extra)}")

    try:
        index = yaml.safe_load((ROOT / "index.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        fail(f"index.yaml: {exc}")
        index = {}
    if index.get("schema") != 1:
        fail("index.yaml: schema muss 1 sein")
    eintraege = index.get("lists") or []
    gesehen = set()
    for i, e in enumerate(eintraege):
        wo = f"index.yaml lists[{i}]"
        if not isinstance(e, dict):
            fail(f"{wo}: kein Mapping")
            continue
        for key in INDEX_FIELDS:
            if key not in e or e[key] in (None, "", []):
                fail(f"{wo}: '{key}' fehlt")
        pfad = e.get("path")
        if pfad not in listen:
            fail(f"{wo}: path {pfad!r} ist keine .ktl unter lists/")
            continue
        gesehen.add(pfad)
        dir_, m, zahl = listen[pfad]
        if e.get("digest") != sha(dir_ / "terms.tsv"):
            fail(f"{wo}: digest passt nicht zu {pfad}/terms.tsv ({sha(dir_ / 'terms.tsv')})")
        if e.get("manifest_digest") != sha(dir_ / "manifest.yaml"):
            fail(f"{wo}: manifest_digest passt nicht zu {pfad}/manifest.yaml ({sha(dir_ / 'manifest.yaml')})")
        if e.get("terms") != zahl:
            fail(f"{wo}: terms {e.get('terms')} statt {zahl}")
        for key in ("name", "version", "license", "origin", "kind", "description"):
            if str(e.get(key)) != str(m.get(key)):
                fail(f"{wo}: {key} {e.get(key)!r} weicht vom Manifest ab ({m.get(key)!r})")
        if langs(e.get("lang")) != langs(m.get("lang")):
            fail(f"{wo}: lang weicht vom Manifest ab")
        tag = str(e.get("tag") or "")
        if not tag.startswith("v"):
            fail(f"{wo}: tag {tag!r} ist kein Versions-Tag (vX.Y.Z)")
        if e.get("source") != f"{RAW}/{tag}/{pfad}":
            fail(f"{wo}: source muss {RAW}/{tag}/{pfad} sein")
    for pfad in sorted(set(listen) - gesehen):
        fail(f"{pfad}: fehlt in index.yaml")

    for msg in fehler:
        print(f"FEHLER {msg}")
    if not fehler:
        print(f"ok: {len(listen)} Liste(n), index.yaml stimmt")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
