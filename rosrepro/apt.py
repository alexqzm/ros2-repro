"""Parsing of apt indexes: InRelease and Packages."""

from __future__ import annotations

import gzip


def strip_clearsign(text: str) -> str:
    """Text of an InRelease file without the PGP header and signature (with "- " lines unescaped)."""
    lines = text.splitlines()
    if not lines or not lines[0].startswith("-----BEGIN PGP SIGNED MESSAGE-----"):
        return text
    i = 1
    while i < len(lines) and lines[i].strip():    # Hash: ... headers up to the empty line
        i += 1
    lines = lines[i + 1:]
    if "-----BEGIN PGP SIGNATURE-----" in lines:
        lines = lines[:lines.index("-----BEGIN PGP SIGNATURE-----")]
    return "\n".join(ln[2:] if ln.startswith("- ") else ln for ln in lines)


def inrelease(text: str) -> dict:
    """InRelease fields (Date, Suite, Codename, ...) and SHA256: {path: (size, hash)}."""
    fields: dict = {}
    sha: dict = {}
    cur = None
    for ln in strip_clearsign(text).splitlines():
        if not ln.strip():
            continue
        if ln[0] in " \t":
            if cur == "SHA256":
                digest, size, path = ln.split()
                sha[path] = (int(size), digest)
            continue
        cur, _, value = ln.partition(":")
        if value.strip():
            fields[cur] = value.strip()
    fields["SHA256"] = sha
    return fields


def stanzas(text: str):
    """Records of a Packages index as field dictionaries; continuation lines are joined with \\n."""
    cur: dict = {}
    key = None
    for ln in text.splitlines():
        if not ln.strip():
            if cur:
                yield cur
            cur, key = {}, None
            continue
        if ln[0] in " \t":
            if key is not None:
                cur[key] += "\n" + ln.strip()
            continue
        key, _, value = ln.partition(":")
        cur[key] = value.strip()
    if cur:
        yield cur


def read_packages(path: str) -> list[dict]:
    """Packages or Packages.gz from disk."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return list(stanzas(data.decode("utf-8")))
