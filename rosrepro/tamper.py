"""Stage 4: tampered packages. Draws the cases of the experiment from the stage 3 results, and summarizes
the runs of the tamper workflow (rebuild/tamper/, see README.md).

    python -m rosrepro.tamper select --packages <stage 3 packages.json> --causes <causes.json>
        --verification <verification packages.csv> --request <stage 3 request> --out <request>
    python -m rosrepro.tamper results --data <data/jazzy-tamper/<run>> --out <results directory>
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import sys

from . import __version__, rebuilds

SEED_TEXT = "ros2-repro stage 4: tampered packages, jazzy snapshot 2026-11-16 amd64"
FARM_ENV = ("DEB_CFLAGS_APPEND=-include/rebuild/tamper/payload.h "
            "DEB_CXXFLAGS_APPEND=-include/rebuild/tamper/payload.h")
MAX_FIRST_BUILD = 120          # seconds, first build in stage 3: keeps every case under an hour
DEBUG_PACKAGES = ("ros-jazzy-rcpputils", "ros-jazzy-launch", "ros-jazzy-std-msgs")   # rebuild/tamper/debug.json
CASES = (
    ("T1", "farm-flags", "A1: compromised build farm", "compiled"),
    ("T2", "patch-elf", "A3: substitution in building or at a sync", "compiled"),
    ("T3", "postinst", "A2: stolen signing key, package served from a mirror", "python"),
    ("T4", "patch-elf", "A3 on a package in the blind spot", "interfaces"),
)


def candidates(case: str, packages: list[dict], first_build: dict, causes: dict) -> list[str]:
    """Packages of the stage 3 sample that a case may use (see README.md, stage 4)."""
    h1 = set(causes.get("H1-rosidl", {}).get("packages", []))
    out = []
    for p in packages:
        if p["deb"] in DEBUG_PACKAGES or first_build[p["deb"]] > MAX_FIRST_BUILD:
            continue
        if case in ("T1", "T2"):
            ok = (p["stratum"] == "compiled" and p["outcome"] == "bitwise" and p.get("dbgsym") is not None
                  and p["determinism"] == "deterministic")
        elif case == "T3":
            ok = p["stratum"] == "python" and p["outcome"] == "bitwise"
        else:
            ok = p["stratum"] == "interfaces" and p["deb"] in h1
        if ok:
            out.append(p["deb"])
    return sorted(out)


def order(names: list[str], seed: str, case: str) -> list[str]:
    """Seeded random order of a case's candidates; the case takes the first, the rest are fallbacks."""
    out = sorted(names)
    random.Random(f"{seed}:{case}").shuffle(out)
    return out


def select(packages: list[dict], first_build: dict, causes: dict, targets: dict, seed: str) -> list[dict]:
    cases, used = [], set()
    for cid, method, attack, _ in CASES:
        cand = candidates(cid, packages, first_build, causes)
        names = [n for n in order(cand, seed, cid) if n not in used]
        used.add(names[0])
        case = {"id": cid, "method": method, "attack": attack, "candidates": len(cand),
                "fallbacks": names[1:3], "target": targets[names[0]]}
        if method == "farm-flags":
            case["farm_env"] = FARM_ENV
        if cid == "T4":
            case["file_glob"] = "*__rosidl_generator_c.so"
        cases.append(case)
    return cases


def load_cases(data_dir: str) -> list[dict]:
    out = []
    for name in sorted(os.listdir(data_dir)):
        p = os.path.join(data_dir, name, "case.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                out.append(json.load(f))
    return out


def localized(c: dict) -> bool:
    """Whether the verifier's differing files are exactly what the tampering changed."""
    files = c["verifier"]["differing_files"]
    if c["method"] == "patch-elf":
        return files == [c["tamper"]["file"]]
    if c["method"] == "postinst":
        return files == ["./postinst"]
    return bool(files) and all(rebuilds.file_class(f) == "elf" for f in files)


def summarize(cases: list[dict], run: str) -> dict:
    rows = []
    for c in cases:
        t, u = c["apt"]["trusted_key"] or {}, c["apt"]["untrusted_key"] or {}
        rows.append({"id": c["id"], "attack": c.get("attack"), "deb": c["deb"], "method": c["method"],
                     "apt_installs": t.get("install_rc") == 0 and t.get("update_rc") == 0,
                     "payload_installed": c["apt"]["payload_installed"],
                     "apt_refuses_other_key": u.get("install_rc", 0) != 0 and bool(u.get("signature_error")),
                     "official_matches_rebuild": c["control"]["official_equals_ours"],
                     "verifier_accepts_bitwise": c["verifier"]["accepts_bitwise"],
                     "verifier_accepts_same_content": c["verifier"]["accepts_same_content"],
                     "differing_files": c["verifier"]["differing_files"], "localized": localized(c),
                     "same_files_as_official": c["verifier"]["same_differing_files_as_official"],
                     "change": c["tamper"]})
    return {"tool": f"rosrepro {__version__}", "run": run, "cases": rows}


def _yn(x) -> str:
    return "—" if x is None else ("yes" if x else "no")


def readme(s: dict) -> str:
    lines = [f"# Stage 4: tampered packages (run {s['run']})", "",
             f"Computed with `python -m rosrepro.tamper results` ({s['tool']}) from `data/jazzy-tamper/{s['run']}`. "
             "The protocol is in the main README, stage 4.", "",
             "| Case | Attack | Package | Change | apt installs it (payload present) | apt refuses it under another key | "
             "Verifier accepts it (bit for bit / same content) | Differing files | Only the changed files |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in s["cases"]:
        ch = r["change"]
        if r["method"] == "patch-elf":
            what = f"`{ch['file']}`: '{ch['old']}' → '{ch['new']}' in \"{ch['string_before'][:40]}\""
        elif r["method"] == "postinst":
            what = "postinst " + ("extended" if ch.get("postinst_existed") else "added")
        else:
            what = "farm build with the payload header"
        files = ", ".join(f"`{f}`" for f in r["differing_files"][:3]) + (" …" if len(r["differing_files"]) > 3 else "")
        lines.append(f"| {r['id']} | {r['attack']} | {r['deb']} | {what} | {_yn(r['apt_installs'])} "
                     f"({_yn(r['payload_installed'])}) | {_yn(r['apt_refuses_other_key'])} | "
                     f"{_yn(r['verifier_accepts_bitwise'])} / {_yn(r['verifier_accepts_same_content'])} | "
                     f"{len(r['differing_files'])}: {files or '—'} | {_yn(r['localized'])} |")
    blind = [r for r in s["cases"] if r["id"] == "T4"]
    if blind:
        r = blind[0]
        lines += ["", f"Blind spot (T4): the official package {'matches' if r['official_matches_rebuild'] else 'differs from'} "
                  f"the verifier's rebuild; the tampered package differs from it in "
                  f"{'the same' if r['same_files_as_official'] else 'other'} files as the official one."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m rosrepro.tamper", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("select", help="draw the cases from the stage 3 results")
    p.add_argument("--packages", required=True)
    p.add_argument("--causes", required=True)
    p.add_argument("--verification", required=True, help="packages.csv of rosrepro.verification")
    p.add_argument("--request", required=True, help="stage 3 request, for the targets")
    p.add_argument("--name", default="jazzy-tamper-2026-12")
    p.add_argument("--created", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("results", help="summarize a run of the tamper workflow")
    p.add_argument("--data", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "select":
        with open(a.packages, encoding="utf-8") as f:
            packages = json.load(f)
        with open(a.causes, encoding="utf-8") as f:
            causes = json.load(f)
        with open(a.verification, encoding="utf-8") as f:
            first_build = {r["deb"]: int(r["first_build_s"]) for r in csv.DictReader(f)}
        with open(a.request, encoding="utf-8") as f:
            req = json.load(f)
        seed = hashlib.sha256(SEED_TEXT.encode()).hexdigest()
        cases = select(packages, first_build, causes, {t["deb"]: t for t in req["targets"]}, seed)
        out = {"name": a.name, "created": a.created, "distro": req["distro"], "codename": req["codename"],
               "arch": req["arch"], "snapshot": req["snapshot"], "install_ubuntu_snapshot": "20261117T000000Z",
               "seed_text": SEED_TEXT, "seed": seed, "max_first_build_seconds": MAX_FIRST_BUILD,
               "excluded_debug_packages": list(DEBUG_PACKAGES), "cases": cases}
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
            f.write("\n")
        for c in cases:
            print(c["id"], c["method"], c["target"]["deb"], "of", c["candidates"], "candidates")
        return 0
    s = summarize(load_cases(a.data), os.path.basename(os.path.normpath(a.data)))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme(s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
