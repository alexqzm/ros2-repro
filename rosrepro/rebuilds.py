"""Results of stages 2–3: rebuilds of ROS build farm packages (result.json files under data/, see rebuild/).

    python -m rosrepro.rebuilds --results <run directory under data/> --out <results directory>
        [--stage 3] [--request <request with sampling.population_sizes>] [--causes <mismatch classes, JSON>]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter

from . import __version__

OUTCOMES = ("bitwise", "deb_only", "differs", "failed")


def outcome(r: dict) -> str:
    """bitwise: the package and its -dbgsym match; deb_only: only the package matches; differs; failed: not built."""
    if r.get("status") != "ok" or not r.get("main") or r["main"].get("ours") is None:
        return "failed"
    if not r["main"]["identical"]:
        return "differs"
    if r.get("dbgsym") and not r["dbgsym"]["identical"]:
        return "deb_only"
    return "bitwise"


def determinism(r: dict) -> str | None:
    """Whether our two builds match; if not, whether PYTHONHASHSEED=0 makes them match."""
    rep = r.get("repeat")
    if not rep:
        return None
    if rep["identical_to_run1"]:
        return "deterministic"
    hs = r.get("hashseed")
    if hs and hs["run3_identical_to_run4"]:
        return "hashseed"          # the difference goes away with a fixed PYTHONHASHSEED
    return "nondeterministic"


_PATH = re.compile(r"^(?:│ )*[├└]── (\./\S+)")


def differing_files(diffoscope_text: str) -> list[str]:
    """Paths of the differing files inside the package (diffoscope tree lines such as ├── ./path)."""
    out = []
    for ln in diffoscope_text.splitlines():
        m = _PATH.match(ln.replace("│ ", "│ "))
        if m and m.group(1) not in ("./md5sums",):
            out.append(m.group(1))
    return sorted(set(out))


def file_class(path: str) -> str:
    if path in ("./control",):
        return "control"
    if re.search(r"\.(so(\.\d+)*|a)$", path) or "/lib/" in path and not re.search(r"\.\w+$", path):
        return "elf"
    if path.endswith(".debug"):
        return "debug"
    if re.search(r"\.(c|cc|cpp|cxx|h|hh|hpp|hxx)$", path):
        return "generated_source"
    if re.search(r"\.(py|pyc)$", path):
        return "python"
    return "other"


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def load(results_dir: str) -> list[dict]:
    rows = []
    for name in sorted(os.listdir(results_dir)):
        p = os.path.join(results_dir, name, "result.json")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        r["outcome"] = outcome(r)
        r["determinism"] = determinism(r)
        files = []
        for rep in ("diffoscope-deb.txt",):
            q = os.path.join(results_dir, name, rep)
            if os.path.isfile(q):
                with open(q, encoding="utf-8", errors="replace") as f:
                    files = differing_files(f.read())
        r["differing_files"] = files
        r["differing_classes"] = sorted({file_class(x) for x in files})
        r["run"] = os.path.basename(os.path.normpath(results_dir))
        rows.append(r)
    return rows


def combine(dirs: list[str]) -> list[dict]:
    """Result of each package over several runs: the first run in which it was built (status ok),
    or the last attempt if it was never built. attempts lists all runs of the package in order."""
    best: dict = {}
    for d in dirs:
        for r in load(d):
            prev = best.get(r["deb"])
            attempts = (prev["attempts"] if prev else []) + [r["run"]]
            if prev is None or (prev["status"] != "ok"):
                r["attempts"] = attempts
                best[r["deb"]] = r
            else:
                prev["attempts"] = attempts
    return [best[k] for k in sorted(best)]


def summary(rows: list[dict]) -> dict:
    n = len(rows)
    oc = Counter(r["outcome"] for r in rows)
    built = [r for r in rows if r["outcome"] != "failed"]
    k = oc["bitwise"]
    res = {"tool": f"rosrepro {__version__}", "targets": n, "outcomes": {o: oc.get(o, 0) for o in OUTCOMES},
           "bitwise_share": k / n if n else math.nan, "bitwise_wilson95": wilson(k, n),
           "built": len(built), "bitwise_share_of_built": k / len(built) if built else math.nan,
           "bitwise_wilson95_of_built": wilson(k, len(built)),
           "determinism": dict(Counter(r["determinism"] for r in built)),
           "env_exact": sum(1 for r in built if r.get("installed_ros_built_later") == 0),
           "source_from": dict(Counter(r.get("source_from") for r in rows)),
           "by_stratum": {}, "differing_classes": dict(Counter(c for r in built for c in r["differing_classes"]))}
    for s in sorted({r.get("stratum") for r in rows}, key=str):
        sub = [r for r in rows if r.get("stratum") == s]
        res["by_stratum"][s] = {"n": len(sub), **{o: sum(r["outcome"] == o for r in sub) for o in OUTCOMES}}
    return res


def deb_identical(r: dict) -> bool:
    """Whether the package itself (without -dbgsym) matches: the main measure of stage 3."""
    return r["outcome"] in ("bitwise", "deb_only")


def stratified(rows: list[dict], population_sizes: dict) -> dict:
    """Stratified estimate of the share of packages that match bit for bit (without -dbgsym), stratum weights N_h/N;
    95% interval from the normal approximation with the finite population correction (1 - n_h/N_h)."""
    total = sum(population_sizes.values())
    est = var = 0.0
    per = {}
    for h, nh_pop in sorted(population_sizes.items()):
        sub = [r for r in rows if r.get("stratum") == h]
        n = len(sub)
        if n == 0:
            continue
        k = sum(deb_identical(r) for r in sub)
        p, w = k / n, nh_pop / total
        est += w * p
        if n > 1:
            var += w * w * (1 - n / nh_pop) * p * (1 - p) / (n - 1)
        per[h] = {"N": nh_pop, "n": n, "k": k, "share": p, "wilson95": wilson(k, n)}
    half = 1.959963984540054 * math.sqrt(var)
    return {"estimate": est, "ci95_normal": (est - half, est + half), "strata": per}


def _pct(x: float) -> str:
    return "—" if x != x else f"{100 * x:.1f}"


def readme(rows: list[dict], s: dict, title: str, runs: list[str] = (), confirm: list[dict] = (),
           stage: int = 2) -> str:
    lo, hi = s["bitwise_wilson95"]
    names = {"bitwise": "bit for bit", "deb_only": "package only", "differs": "differs", "failed": "not built"}
    lines = [f"# Stage {stage}: rebuild of ROS build farm packages ({title})", "",
             f"Computed with `python -m rosrepro.rebuilds` ({s['tool']}). Runs (`data/jazzy-rebuild/`): "
             f"{', '.join(runs) or title}; the result of a package comes from the first run in which it was built.",
             "", "## Summary", "",
             f"- Packages: {s['targets']}; " + ", ".join(f"{names[o]}: {s['outcomes'][o]}" for o in OUTCOMES) + ".",
             f"- Share reproducible bit for bit: {_pct(s['bitwise_share'])}%, 95% Wilson interval "
             f"{_pct(lo)}% to {_pct(hi)}%; among the built packages ({s['built']}): {_pct(s['bitwise_share_of_built'])}%."]
    if "stratified" in s:
        st = s["stratified"]
        lines.append(f"- Stratified estimate of the share of matching packages (stratum weights N_h/N): {_pct(st['estimate'])}%, "
                     f"95% interval {_pct(st['ci95_normal'][0])}% to {_pct(st['ci95_normal'][1])}% "
                     "(normal approximation with the finite population correction).")
    if confirm:
        c = s.get("bitwise_with_corrected_environment")
        if c:
            lines.append(f"- With the environment corrected (confirming rebuilds below): {c['k']} of {c['n']}, "
                         f"{_pct(c['k'] / c['n'])}%, Wilson interval {_pct(c['wilson95'][0])}% to {_pct(c['wilson95'][1])}%.")
    lines += ["- Our two builds: " + ", ".join(f"{k}: {v}" for k, v in sorted(s["determinism"].items(), key=str)) + ".",
              f"- ROS environment restored exactly (no ROS package built later than the official one): {s['env_exact']} of {s['built']}.",
              "- Sources: " + ", ".join(f"{k}: {v}" for k, v in sorted(s["source_from"].items(), key=str)) + ".",
              "", "## By stratum", "", "| Stratum | Packages | Bit for bit | Package only | Differs | Not built |", "|---|---|---|---|---|---|"]
    for k, v in s["by_stratum"].items():
        lines.append(f"| {k} | {v['n']} | {v['bitwise']} | {v['deb_only']} | {v['differs']} | {v['failed']} |")
    if "stratified" in s:
        lines += ["", "Shares of matching packages by stratum (N_h: size of the stratum in the population):", "",
                  "| Stratum | N_h | n_h | Matched | Share | Wilson interval |", "|---|---|---|---|---|---|"]
        for h, v in s["stratified"]["strata"].items():
            lines.append(f"| {h} | {v['N']} | {v['n']} | {v['k']} | {_pct(v['share'])}% | "
                         f"{_pct(v['wilson95'][0])}% to {_pct(v['wilson95'][1])}% |")
    if s.get("hidden_inputs"):
        lines += ["", "## Hidden inputs: classes of mismatches", "",
                  "The labels are in `causes.json` next to this README; packages that matched after the environment "
                  "was corrected are counted in their class.", "",
                  "| Class | Packages | Package names | Evidence |", "|---|---|---|---|"]
        for key, c in s["hidden_inputs"].items():
            pk = ", ".join(p.removeprefix("ros-jazzy-") for p in c["packages"])
            lines.append(f"| {key}: {c['title']} | {len(c['packages'])} | {pk} | {c['evidence']} |")
    lines += ["", "## Packages", "", "| Package | Stratum | Result | Two builds | ROS later | Sources | Run | Differing files |",
              "|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (OUTCOMES.index(r["outcome"]), r["deb"])):
        diff = ", ".join(f"`{x}`" for x in r["differing_files"][:2]) + (" …" if len(r["differing_files"]) > 2 else "")
        lines.append(f"| {r['deb']} | {r.get('stratum')} | {names[r['outcome']]} | {r['determinism'] or '—'} | "
                     f"{r.get('installed_ros_built_later', '—')} | {r.get('source_from') or '—'} | "
                     f"{' → '.join(x.rsplit('-run', 1)[-1] for x in r.get('attempts', [r.get('run', '')]))} | {diff or '—'} |")
    if confirm:
        lines += ["", "## Check of dependency drift", "",
                  "| Package | ROS snapshot for the environment | ROS later | Result | Two builds |", "|---|---|---|---|---|"]
        for r in confirm:
            lines.append(f"| {r['deb']} | {r.get('ros_snapshot')} | {r.get('installed_ros_built_later', '—')} | "
                         f"{names[r['outcome']]} | {r['determinism'] or '—'} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m rosrepro.rebuilds", description=__doc__.splitlines()[0])
    ap.add_argument("--results", action="append", required=True,
                    help="run directory; may be repeated: the main run, then the reruns")
    ap.add_argument("--confirm", action="append", default=[], help="directory of a confirming run")
    ap.add_argument("--title", default=None)
    ap.add_argument("--stage", type=int, default=2, help="stage number in the README title")
    ap.add_argument("--request", default=None,
                    help="request with sampling.population_sizes, for the stratified estimate and the shares by stratum")
    ap.add_argument("--causes", default=None,
                    help="JSON with the mismatch classes: {class: {title, packages, evidence}}; copied to --out")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    rows = combine(a.results)
    confirm = [r for d in a.confirm for r in load(d)]
    s = summary(rows)
    if a.request:
        with open(a.request, encoding="utf-8") as f:
            s["stratified"] = stratified(rows, json.load(f)["sampling"]["population_sizes"])
    if a.causes:
        with open(a.causes, encoding="utf-8") as f:
            causes = json.load(f)
        known = {r["deb"] for r in rows}
        unknown = sorted(p for c in causes.values() for p in c["packages"] if p not in known)
        if unknown:
            raise SystemExit(f"--causes: packages not among the results: {', '.join(unknown)}")
        s["hidden_inputs"] = causes
    s["runs"] = [os.path.basename(os.path.normpath(d)) for d in a.results]
    s["confirm"] = [{k: r.get(k) for k in ("deb", "ros_snapshot", "outcome", "determinism", "installed_ros_built_later")}
                    for r in confirm]
    s["causes"] = {}
    for r in rows:
        if r["outcome"] == "differs":
            if r["determinism"] == "hashseed":
                c = "rosidl: set iteration order (PYTHONHASHSEED)"
            elif (r.get("installed_ros_built_later") or 0) > 0:
                c = "ROS dependency drift (environment snapshot)"
            else:
                c = "other"
            s["causes"].setdefault(c, []).append(r["deb"])
    k = s["outcomes"]["bitwise"] + sum(1 for r in confirm if r["outcome"] == "bitwise")
    s["bitwise_with_corrected_environment"] = {"k": k, "n": s["targets"], "wilson95": wilson(k, s["targets"])}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme(rows, s, a.title or s["runs"][0], s["runs"], confirm, stage=a.stage))
    if a.causes:
        with open(os.path.join(a.out, "causes.json"), "w", encoding="utf-8") as f:
            json.dump(s["hidden_inputs"], f, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out, "packages.json"), "w", encoding="utf-8") as f:
        json.dump([{k: r.get(k) for k in ("deb", "version", "stratum", "outcome", "determinism", "source_from",
                                          "installed_ros_built_later", "attempts", "differing_files", "image",
                                          "ubuntu_snapshot", "ros_snapshot", "main", "dbgsym", "repeat", "hashseed")}
                   for r in rows], f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
