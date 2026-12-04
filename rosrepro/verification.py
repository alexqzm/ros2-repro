"""What an independent verifier can check today and what it costs, from the rebuilds of stage 3.

    python -m rosrepro.verification --results <run directory> [--results ...] --confirm <run directory>
        --causes <mismatch classes, JSON> --request <request with sampling.population_sizes>
        --snapshots <stage 1 data>/snapshots --out <results directory>

Three levels of verification are counted for every package of the sample:

- bitwise: the official .deb equals the rebuilt one byte for byte;
- environment: bitwise once the ROS environment is taken from a snapshot in which every ROS dependency
  was built before the official package (the confirming rebuilds);
- content: every file of the package, with its mode, owner and link target, and every control file
  (md5sums, maintainer scripts) equals the rebuilt one; only modification times in the tar listings
  differ. A modification time carries no code, so this level is as strong as bitwise against code
  injection.

The time to verify one package is prep + environment + build phase - (builds - 1) x first build: the
pipeline built every package twice, or four times when the first two builds differed, and each repeat
is assumed to take as long as the first build. The cost of a snapshot interval is the number of new
builds in it (ros-jazzy-* packages without -dbgsym whose version, with the build timestamp, differs
from the previous snapshot) times the mean time per package.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import os
import random
import re
import statistics
import sys
from collections import Counter

from . import __version__, rebuilds

LEVELS = ("bitwise", "environment", "content")
SEED = 20261204
PARALLEL = 20
_TS = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d+)?")
_DIFF = re.compile(r"^((?:│ )+)([-+])(.*)$")
_SECTION = re.compile(r"^((?:│ )*)[├└]── (.*)$")
TRUNCATED = "Max text output size reached"


def mtime_only(diffoscope_text: str) -> bool:
    """True if a diffoscope report of two .deb files shows nothing but different modification times in the
    listings of the inner tar archives (control.tar and data.tar). The listing of the outer ar archive is
    ignored: the compressed size of data.tar changes with any mtime. A truncated report proves nothing."""
    if TRUNCATED in diffoscope_text:
        return False
    minus, plus = [], []
    for ln in diffoscope_text.splitlines():
        m = _DIFF.match(ln)
        if m:
            if m.group(1).count("│") >= 3:
                (minus if m.group(2) == "-" else plus).append(_TS.sub("<mtime>", m.group(3)))
            continue
        m = _SECTION.match(ln)
        if m and m.group(1).count("│") >= 1 and not re.match(r"(file list|stat \{\}|data\.tar|control\.tar)", m.group(2)):
            return False               # a file inside the package differs
    return len(minus) == len(plus) and minus == plus


def verify_seconds(prep: float, env: float, phase: float, first_build: float, builds: int) -> float:
    return prep + env + phase - (builds - 1) * first_build


def new_builds(prev: dict, cur: dict) -> int:
    """Packages of a snapshot whose version (with the build timestamp) differs from the previous snapshot."""
    return sum(1 for k, v in cur.items() if prev.get(k) != v)


def snapshot_versions(path: str, prefix: str = "ros-jazzy-") -> dict:
    """Package -> version from a Packages.gz, ROS packages without -dbgsym."""
    out, cur = {}, {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for ln in list(f) + [""]:
            ln = ln.rstrip("\n")
            if not ln:
                name = cur.get("Package", "")
                if name.startswith(prefix) and not name.endswith("-dbgsym"):
                    out[name] = cur.get("Version")
                cur = {}
            elif not ln.startswith(" ") and ":" in ln:
                k, v = ln.split(":", 1)
                cur[k] = v.strip()
    return out


def bootstrap_mean(values: list[float], reps: int = 10000, seed: int = SEED) -> tuple[float, float]:
    rnd = random.Random(seed)
    n = len(values)
    means = sorted(sum(rnd.choice(values) for _ in range(n)) / n for _ in range(reps))
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def _quantile(xs: list[float], q: float) -> float:
    return statistics.quantiles(xs, n=100, method="inclusive")[int(q * 100) - 1]


def packages(run_dirs: list[str], confirm_dirs: list[str], causes: dict) -> list[dict]:
    by_run = {os.path.basename(os.path.normpath(d)): d for d in run_dirs}
    confirmed = {r["deb"] for d in confirm_dirs for r in rebuilds.load(d) if r["outcome"] == "bitwise"}
    cls = {deb: c for c, v in causes.items() for deb in v["packages"]}
    rows = []
    for r in rebuilds.combine(run_dirs):
        d = os.path.join(by_run[r["run"]], r["deb"])
        with open(os.path.join(d, "build_seconds"), encoding="utf-8") as f:
            first = int(f.read().strip())
        dl = []
        with open(os.path.join(d, "uris.txt"), encoding="utf-8") as f:
            for ln in f:
                if ln.startswith("'"):
                    _, name, size, digest = ln.split()[:4]
                    dl.append((name, digest, int(size)))
        meta, truncated = None, False
        if r["outcome"] != "bitwise":
            with open(os.path.join(d, "diffoscope-deb.txt"), encoding="utf-8", errors="replace") as f:
                text = f.read()
            truncated = TRUNCATED in text
            meta = not r["differing_files"] and mtime_only(text)
        builds = 4 if r.get("hashseed") else 2
        level = ("bitwise" if r["outcome"] == "bitwise" else "environment" if r["deb"] in confirmed
                 else "content" if meta else "none")
        rows.append({"deb": r["deb"], "stratum": r.get("stratum"), "outcome": r["outcome"], "class": cls.get(r["deb"]),
                     "level": level, "mtime_only": meta, "report_truncated": truncated,
                     "differing_files": r["differing_files"],
                     "prep": r["prep_seconds"], "env": r["env_seconds"], "phase": r["build_seconds"],
                     "first_build": first, "builds": builds,
                     "verify": verify_seconds(r["prep_seconds"], r["env_seconds"], r["build_seconds"], first, builds),
                     "download": dl, "run": r["run"]})
    return rows


def passes(row: dict, level: str) -> bool:
    order = {"bitwise": 0, "environment": 1, "content": 2, "none": 3}
    return order[row["level"]] <= order[level]


def summarize(rows: list[dict], population_sizes: dict, intervals: list[dict]) -> dict:
    n, total = len(rows), sum(population_sizes.values())
    res = {"tool": f"rosrepro {__version__}", "packages": n, "population": total, "levels": {}}
    for lev in LEVELS:
        k = sum(passes(r, lev) for r in rows)
        st = rebuilds.stratified([{"stratum": r["stratum"], "outcome": "bitwise" if passes(r, lev) else "differs"}
                                  for r in rows], population_sizes)
        lo, hi = st["ci95_normal"]
        res["levels"][lev] = {"k": k, "share": k / n, "wilson95": rebuilds.wilson(k, n),
                              "stratified": st["estimate"], "stratified_ci95": (lo, hi),
                              "unverifiable_in_population": total * (1 - st["estimate"]),
                              "unverifiable_in_population_ci95": (total * (1 - hi), total * (1 - lo)),
                              "by_stratum": {h: {"n": v["n"], "k": v["k"]} for h, v in st["strata"].items()}}
    rest = [r for r in rows if r["level"] == "none"]
    files = [len(r["differing_files"]) for r in rest]
    res["content_differs"] = {
        "packages": len(rest), "classes": dict(Counter(r["class"] for r in rest)),
        "by_stratum": dict(Counter(r["stratum"] for r in rest)),
        "differing_files": {"median": statistics.median(files) if files else None, "min": min(files, default=None),
                            "max": max(files, default=None),
                            "classes": dict(Counter(rebuilds.file_class(f) for r in rest for f in r["differing_files"]))},
        "reports_truncated": sorted(r["deb"] for r in rest if r["report_truncated"])}
    res["mtime_only_classes"] = dict(Counter(r["class"] for r in rows if r["mtime_only"]))
    v = [r["verify"] for r in rows]
    lo, hi = bootstrap_mean(v)
    mean = sum(v) / n
    res["cost"] = {
        "verify_seconds": {"median": statistics.median(v), "q1": _quantile(v, 0.25), "q3": _quantile(v, 0.75),
                           "mean": mean, "mean_ci95_bootstrap": (lo, hi), "max": max(v),
                           "by_stratum_median": {h: statistics.median([r["verify"] for r in rows if r["stratum"] == h])
                                                 for h in sorted({r["stratum"] for r in rows})}},
        "component_medians": {"prep": statistics.median(r["prep"] for r in rows),
                              "environment": statistics.median(r["env"] for r in rows),
                              "first_build": statistics.median(r["first_build"] for r in rows),
                              "install_and_overhead": statistics.median(r["phase"] - r["builds"] * r["first_build"]
                                                                        for r in rows)},
        "bootstrap": {"replicates": 10000, "seed": SEED}}
    per = [sum(s for _, _, s in r["download"]) for r in rows]
    distinct = {(name, digest): s for r in rows for name, digest, s in r["download"]}
    res["download"] = {"per_package_median_bytes": statistics.median(per), "per_package_mean_bytes": sum(per) / n,
                       "sum_bytes": sum(per), "distinct_files": len(distinct), "distinct_bytes": sum(distinct.values())}
    res["snapshot_intervals"] = intervals
    proj = []
    news = [i["new_builds"] for i in intervals]
    for label, builds in (("last interval", intervals[-1]["new_builds"] if intervals else 0),
                          ("median interval", statistics.median(news) if news else 0),
                          ("whole population", total)):
        proj.append({"what": label, "builds": builds, "machine_hours": builds * mean / 3600,
                     "machine_hours_ci95": (builds * lo / 3600, builds * hi / 3600),
                     f"wall_hours_{PARALLEL}_parallel": builds * mean / 3600 / PARALLEL})
    res["projections"] = proj
    return res


def intervals_from(snapshots_dir: str, arch: str = "amd64") -> list[dict]:
    names = sorted(d for d in os.listdir(snapshots_dir) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d)
                   and os.path.isfile(os.path.join(snapshots_dir, d, f"binary-{arch}", "Packages.gz")))
    out, prev = [], None
    for s in names:
        cur = snapshot_versions(os.path.join(snapshots_dir, s, f"binary-{arch}", "Packages.gz"))
        if prev is not None:
            out.append({"from": prev[0], "to": s, "packages": len(cur), "new_builds": new_builds(prev[1], cur)})
        prev = (s, cur)
    return out


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def readme(s: dict, runs: list[str], title: str) -> str:
    lv = s["levels"]
    c = s["cost"]["verify_seconds"]
    cm = s["cost"]["component_medians"]
    dl = s["download"]
    cd = s["content_differs"]
    names = {"bitwise": "Bit for bit", "environment": "Bit for bit, environment corrected", "content": "Same content"}
    lines = [f"# What a verifier can check, and at what cost ({title})", "",
             f"Computed with `python -m rosrepro.verification` ({s['tool']}) from the stage 3 runs "
             f"(`data/jazzy-rebuild/`): {', '.join(runs)}. Definitions are in the module's docstring.", "",
             "## Levels of verification", "",
             f"Sample of {s['packages']} packages; population {s['population']} packages. A higher level accepts "
             "everything that a lower one accepts.", "",
             "| Level | Packages | Share | Wilson interval | Stratified estimate | Unverifiable in the population |",
             "|---|---|---|---|---|---|"]
    for lev in LEVELS:
        v = lv[lev]
        lines.append(f"| {names[lev]} | {v['k']} of {s['packages']} | {_pct(v['share'])} | "
                     f"{_pct(v['wilson95'][0])} to {_pct(v['wilson95'][1])} | {_pct(v['stratified'])} "
                     f"({_pct(v['stratified_ci95'][0])} to {_pct(v['stratified_ci95'][1])}) | "
                     f"about {v['unverifiable_in_population']:.0f} ({v['unverifiable_in_population_ci95'][0]:.0f} to "
                     f"{v['unverifiable_in_population_ci95'][1]:.0f}) |")
    lines += ["", "By stratum (packages that pass each level):", "",
              "| Stratum | n | Bit for bit | Environment corrected | Same content |", "|---|---|---|---|---|"]
    for h, v in sorted(lv["bitwise"]["by_stratum"].items()):
        lines.append(f"| {h} | {v['n']} | {v['k']} | {lv['environment']['by_stratum'][h]['k']} | "
                     f"{lv['content']['by_stratum'][h]['k']} |")
    mo = ", ".join(f"{k}: {v}" for k, v in sorted(s["mtime_only_classes"].items(), key=str))
    lines += ["", f"Packages that differ only in modification times: {mo}.", "",
              "## What stays unverifiable", "",
              f"- Packages whose content differs: {cd['packages']}; by class: "
              + ", ".join(f"{k}: {v}" for k, v in sorted(cd["classes"].items(), key=str))
              + "; by stratum: " + ", ".join(f"{k}: {v}" for k, v in sorted(cd["by_stratum"].items(), key=str)) + ".",
              f"- Differing files per package: median {cd['differing_files']['median']}, from "
              f"{cd['differing_files']['min']} to {cd['differing_files']['max']}; by kind: "
              + ", ".join(f"{k}: {v}" for k, v in sorted(cd["differing_files"]["classes"].items(), key=str))
              + ". Every other file of these packages matches"
              + (f", except that the diffoscope report of {', '.join(cd['reports_truncated'])} was cut at its 2 MB "
                 "limit and may hide further differing files." if cd["reports_truncated"] else "."), "",
              "## Cost", "",
              f"- Time to verify one package: median {c['median']:.0f} s (quartiles {c['q1']:.0f} and {c['q3']:.0f} s), "
              f"mean {c['mean']:.1f} s (bootstrap 95% interval {c['mean_ci95_bootstrap'][0]:.1f} to "
              f"{c['mean_ci95_bootstrap'][1]:.1f} s), at most {c['max']:.0f} s. Median by stratum: "
              + ", ".join(f"{k} {v:.0f} s" for k, v in c["by_stratum_median"].items()) + ".",
              f"- Median components: sources {cm['prep']:.0f} s, environment download {cm['environment']:.0f} s, "
              f"one build {cm['first_build']:.1f} s, installation and the rest {cm['install_and_overhead']:.0f} s.",
              f"- Download per package with an empty cache: median {dl['per_package_median_bytes'] / 1e6:.0f} MB, "
              f"mean {dl['per_package_mean_bytes'] / 1e6:.0f} MB; {dl['sum_bytes'] / 1e9:.1f} GB for the whole sample, "
              f"but only {dl['distinct_bytes'] / 1e9:.2f} GB in {dl['distinct_files']} distinct files with a shared cache.",
              "", "New builds between consecutive snapshots (amd64):", "",
              "| From | To | Packages | New builds |", "|---|---|---|---|"]
    for i in s["snapshot_intervals"]:
        lines.append(f"| {i['from']} | {i['to']} | {i['packages']} | {i['new_builds']} |")
    lines += ["", f"Projected machine time (mean time per package; {PARALLEL} jobs in parallel for the wall time):", "",
              "| What | Builds | Machine hours | 95% interval | Wall hours |", "|---|---|---|---|---|"]
    for p in s["projections"]:
        lines.append(f"| {p['what']} | {p['builds']:.0f} | {p['machine_hours']:.0f} | {p['machine_hours_ci95'][0]:.0f} to "
                     f"{p['machine_hours_ci95'][1]:.0f} | {p[f'wall_hours_{PARALLEL}_parallel']:.1f} |")
    lines += ["", "Per package: `packages.csv`."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m rosrepro.verification", description=__doc__.splitlines()[0])
    ap.add_argument("--results", action="append", required=True, help="run directory; may be repeated")
    ap.add_argument("--confirm", action="append", default=[], help="directory of a confirming run")
    ap.add_argument("--causes", required=True, help="JSON with the mismatch classes")
    ap.add_argument("--request", required=True, help="request with sampling.population_sizes")
    ap.add_argument("--snapshots", required=True, help="snapshots directory of the stage 1 data")
    ap.add_argument("--title", default="stage 3")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.causes, encoding="utf-8") as f:
        causes = json.load(f)
    with open(a.request, encoding="utf-8") as f:
        sizes = json.load(f)["sampling"]["population_sizes"]
    rows = packages(a.results, a.confirm, causes)
    s = summarize(rows, sizes, intervals_from(a.snapshots))
    runs = [os.path.basename(os.path.normpath(d)) for d in a.results]
    s["runs"] = runs
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme(s, runs, a.title))
    with open(os.path.join(a.out, "packages.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["deb", "stratum", "outcome", "class", "level", "mtime_only", "differing_files", "prep_s", "env_s",
                    "build_phase_s", "first_build_s", "builds", "verify_s", "download_bytes", "run"])
        for r in rows:
            w.writerow([r["deb"], r["stratum"], r["outcome"], r["class"] or "", r["level"],
                        "" if r["mtime_only"] is None else int(r["mtime_only"]), len(r["differing_files"]), r["prep"],
                        r["env"], r["phase"], r["first_build"], r["builds"], r["verify"],
                        sum(s for _, _, s in r["download"]), r["run"]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
