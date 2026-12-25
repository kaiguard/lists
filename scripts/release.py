#!/usr/bin/env python3
"""Setzt nach dem Merge auf main die Tags aus index.yaml.

Für jeden Eintrag in index.yaml:
- Tag fehlt: er wird auf HEAD gesetzt. Vorher prüft validate.py, dass die
  Dateien in HEAD zu den Digests im Katalog passen.
- Tag existiert: die Dateien im Tag müssen zu den Digests im Katalog passen.
  Sonst zeigt der Katalog auf einen Tag mit anderen Bytes, und ein Fetch
  bräche bei jedem Nutzer ab. Tags werden nie verschoben.

Aufruf: python scripts/release.py [--push]   (Exit 1 bei jedem Fehler)
Ohne --push werden neue Tags nur lokal gesetzt.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=check)


def sha_im_tag(tag: str, path: str) -> str:
    blob = git("show", f"refs/tags/{tag}:{path}").stdout
    return "sha256:" + hashlib.sha256(blob).hexdigest()


def main() -> int:
    push = "--push" in sys.argv[1:]
    index = yaml.safe_load((ROOT / "index.yaml").read_text(encoding="utf-8")) or {}
    fehler, neu = [], []
    for e in index.get("lists") or []:
        tag, pfad = str(e["tag"]), str(e["path"])
        if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}", check=False).returncode:
            git("tag", tag)
            neu.append(tag)
            continue
        for datei, feld in (("terms.tsv", "digest"), ("manifest.yaml", "manifest_digest")):
            try:
                ist = sha_im_tag(tag, f"{pfad}/{datei}")
            except subprocess.CalledProcessError:
                fehler.append(f"{tag}: {pfad}/{datei} fehlt im Tag")
                continue
            if ist != e[feld]:
                fehler.append(f"{tag}: {pfad}/{datei} ist {ist}, index.yaml sagt {e[feld]}")
    for msg in fehler:
        print(f"FEHLER {msg}")
    if fehler:
        # Nichts pushen, solange der Katalog nicht stimmt.
        for tag in neu:
            git("tag", "-d", tag)
        return 1
    for tag in neu:
        print(f"neuer Tag: {tag}")
        if push:
            git("push", "origin", f"refs/tags/{tag}")
    if not neu:
        print("keine neue Fassung")
    return 0


if __name__ == "__main__":
    sys.exit(main())
