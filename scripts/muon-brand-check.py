#!/usr/bin/env python3
"""KAN-12372: prove that Muon CAD ships no SolidCraft Brand Material (LICENSE-BRAND).

    python3 -B scripts/muon-brand-check.py                  # the checkout
    python3 -B scripts/muon-brand-check.py --dist dist/web  # and a built web app

The lists in scripts/muon_brand/ were generated from the upstream revision they name.
"""

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "muon_brand"
# Endpoints of the original project: none may be in a built app.
UPSTREAM = [
    "api.github.com/repos/tangency-labs/solidcraft",
    "github.com/tangency-labs/solidcraft/releases",
    "github.com/tangency-labs/solidcraft/issues/new",
    "github.com/tangency-labs/solidcraft/blob",
    "metrics.solidcraft.io",
    "tickets.solidcraft.io/",
    "https://tickets.solidcraft.io",
    "workshop.solidcraft.io",
    "https://docs.solidcraft.io",
    "ko-fi.com/bherbruck",
    "discord.gg/",
]
# Text files of the web app that a browser shows: these hold no SolidCraft name at all.
PAGES = ["apps/solidcraft-web/index.html", "apps/solidcraft-web/manifest.webmanifest"]


def table(name):
    for line in (DATA / name).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            yield line.split("\t")


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tracked(*patterns):
    out = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", *patterns], cwd=ROOT)
    return [p for p in out.decode().split("\0") if p and (ROOT / p).is_file()]


def shape(svg):
    """An SVG's drawing without comments, title or spacing."""
    svg = re.sub(rb"<!--.*?-->|<title>.*?</title>", b"", svg, flags=re.S)
    return re.sub(rb"\s+", b"", svg)


def check_artwork(errors):
    brand = dict((blob_id, path) for blob_id, path in table("brand-material.tsv"))
    audit = (ROOT / "docs" / "LICENSE-AUDIT.md").read_text(encoding="utf-8")
    attribution = (ROOT / "ATTRIBUTION.md").read_text(encoding="utf-8")
    attribution += "".join(p.read_text(encoding="utf-8") for p in (ROOT / "attribution" / "pending").glob("*.md"))
    for path in brand.values():
        if f"`{path}`" not in audit:
            errors.append(f"docs/LICENSE-AUDIT.md does not list {path}")
    for line in attribution.splitlines():
        if line.startswith("|") and "LICENSE-BRAND" in line and "not covered by LICENSE-BRAND" not in line:
            errors.append(f"attribution still grants a file under LICENSE-BRAND: {line[:100]}")
    for path in tracked():
        data = (ROOT / path).read_bytes()
        if blob(data) in brand:
            errors.append(f"{path} is a byte-for-byte copy of Brand Material {brand[blob(data)]}")
    # Redrawn SVGs differ in their drawing, not only in bytes.
    revision = next(line.split()[5].rstrip(":") for line in (DATA / "brand-material.tsv").read_text().splitlines() if line.startswith("#"))
    for blob_id, path in table("brand-material.tsv"):
        if path.endswith(".svg") and (ROOT / path).is_file():
            old = subprocess.run(["git", "cat-file", "blob", blob_id], cwd=ROOT, capture_output=True)
            if old.returncode == 0 and shape(old.stdout) == shape((ROOT / path).read_bytes()):
                errors.append(f"{path} still draws the upstream artwork ({revision[:10]})")
    for blob_id, path in table("notices.tsv"):
        file = ROOT / path
        # git stores a symbolic link as the blob of its target.
        data = os.readlink(file).encode() if file.is_symlink() else file.read_bytes() if file.is_file() else None
        if data is None or blob(data) != blob_id:
            errors.append(f"licence or notice file changed or missing: {path}")
    return len(brand)


TOKEN = re.compile(r'//[^\n]*|/\*.*?\*/|r(#*)".*?"\1|b?"(?:[^"\\]|\\.)*"|\'(?:\\.[^\']*|[^\\\'])\'', re.S)


def strings_of(source):
    """String literals of Rust source outside comments, with their line numbers."""
    for match in TOKEN.finditer(source):
        text = match.group(0)
        if text.startswith(("\"", "r", "b\"")):
            yield source.count("\n", 0, match.start()) + 1, text[text.index('"') : text.rindex('"') + 1]


def check_name(errors):
    keep = []
    for line in (DATA / "name-keep.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            prefix, needle, _reason = line.split("|")
            keep.append((prefix, needle))
    used = set()
    skip = re.compile(r"(_tests\.rs$|/tests\.rs$|/tests/|/examples/|/benches/|build\.rs$)")
    for path in tracked("crates/*.rs", "apps/solidcraft-web/src/*.rs", "solidcore/*.rs"):
        if skip.search(path):
            continue
        source = (ROOT / path).read_text(encoding="utf-8").split("#[cfg(test)]\nmod ")[0]
        if "SolidCraft" not in source:
            continue
        for number, literal in strings_of(source):
            if "SolidCraft" not in literal:
                continue
            allowed = [
                entry
                for entry in keep
                if path.startswith(entry[0]) and (literal[1:-1] == entry[1][1:] if entry[1].startswith("=") else entry[1] in literal)
            ]
            used.update(allowed)
            if not allowed:
                errors.append(f"{path}:{number}: product name in a string: {literal[:100]}")
    for entry in keep:
        if entry not in used and not entry[0].startswith("solidcore/"):
            errors.append(f"scripts/muon_brand/name-keep.txt: unused entry {entry[0]}|{entry[1]}")
    for path in tracked("assets/locales/*.json"):
        def walk(value, key):
            if isinstance(value, dict):
                for k, v in value.items():
                    walk(k, key)
                    walk(v, k)
            elif isinstance(value, list):
                for v in value:
                    walk(v, key)
            elif isinstance(value, str) and "SolidCraft" in value:
                errors.append(f"{path}: product name in message {key[:60]!r}")

        walk(json.loads((ROOT / path).read_text(encoding="utf-8")), "")
    for path in PAGES:
        if "SolidCraft" in (ROOT / path).read_text(encoding="utf-8"):
            errors.append(f"{path}: product name")


def check_dist(dist, errors):
    brand = dict((blob_id, path) for blob_id, path in table("brand-material.tsv"))
    files = [p for p in sorted(dist.rglob("*")) if p.is_file()]
    if not any(p.suffix == ".wasm" for p in files):
        errors.append(f"{dist}: no built web app here")
    for file in files:
        data = file.read_bytes()
        name = file.relative_to(dist).as_posix()
        if blob(data) in brand:
            errors.append(f"{dist.name}/{name} is Brand Material {brand[blob(data)]}")
        if "solidcraft" in name and file.suffix in (".png", ".svg", ".ico"):
            errors.append(f"{dist.name}/{name}: image served under the upstream name")
        for host in UPSTREAM:
            if host.encode() in data:
                errors.append(f"{dist.name}/{name}: upstream endpoint {host}")
        if file.name in ("index.html", "manifest.webmanifest") and b"SolidCraft" in data:
            errors.append(f"{dist.name}/{name}: product name")
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=pathlib.Path, help="also check a built web app")
    args = parser.parse_args()
    errors = []
    count = check_artwork(errors)
    check_name(errors)
    served = check_dist(args.dist.resolve(), errors) if args.dist else 0
    for error in errors:
        print(error)
    if errors:
        print(f"muon brand check: {len(errors)} problem(s)")
        return 1
    print(f"muon brand check: ok ({count} upstream Brand Material files absent or replaced" + (f", {served} built files clean" if served else "") + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
