"""Stage 4 (see README.md): tampered copies of official packages, a signed local repository for them,
and the verdicts of apt and of the verifier. Python 3 standard library, dpkg-deb, gpg and diffoscope.

    python3 tamper.py patch-elf <official.deb> <out.deb> --report <json> [--file-glob <glob>]
    python3 tamper.py postinst <official.deb> <out.deb> --report <json>
    python3 tamper.py repo <deb> --dir <repository> --gnupghome <dir> --uid <user id>
    python3 tamper.py verdict --case <case.json> --official <deb> --ours <deb> --tampered <deb> --out <dir>

The payloads are inert: one changed character in a string constant, a postinst that writes a marker
file, or (case T1, built by case.sh) a marker string compiled into the objects.
"""

import argparse
import email.utils
import fnmatch
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

MARKER = "ros2-repro stage 4"
POSTINST = ('mkdir -p /var/lib/ros2-repro-stage4 && '
            'echo "$DPKG_MAINTSCRIPT_PACKAGE" > /var/lib/ros2-repro-stage4/postinst-ran')
_PATH = re.compile(r"^(?:│ )*[├└]── (\./\S+)")
_TS = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d+)?")


def digest(path, algo="sha256"):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ar_members(path):
    """Member names of a .deb (an ar archive)."""
    names = []
    with open(path, "rb") as f:
        if f.read(8) != b"!<arch>\n":
            raise ValueError(f"{path}: not an ar archive")
        while True:
            head = f.read(60)
            if len(head) < 60:
                break
            names.append(head[:16].decode().strip().rstrip("/"))
            size = int(head[48:58].decode().strip())
            f.seek(size + size % 2, 1)
    return names


def compression(path):
    data = [m for m in ar_members(path) if m.startswith("data.tar")][0]
    return {".zst": "zstd", ".xz": "xz", ".gz": "gzip", ".bz2": "bzip2"}.get(os.path.splitext(data)[1], "none")


def unpack(deb, root):
    subprocess.run(["dpkg-deb", "-R", deb, root], check=True)


def repack(root, deb, comp):
    os.makedirs(os.path.dirname(os.path.abspath(deb)), exist_ok=True)
    subprocess.run(["dpkg-deb", "--root-owner-group", f"-Z{comp}", "-b", root, deb], check=True,
                   stdout=subprocess.DEVNULL)


def elf_sections(data):
    """Section name -> (offset, size) of a 64-bit little-endian ELF file."""
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError("not a 64-bit little-endian ELF file")
    u = lambda a, b: int.from_bytes(data[a:b], "little")  # noqa: E731
    shoff, shentsize, shnum, shstrndx = u(0x28, 0x30), u(0x3A, 0x3C), u(0x3C, 0x3E), u(0x3E, 0x40)

    def header(i):
        o = shoff + i * shentsize
        return u(o, o + 4), u(o + 0x18, o + 0x20), u(o + 0x20, o + 0x28)

    _, stroff, _ = header(shstrndx)
    out = {}
    for i in range(shnum):
        name, off, size = header(i)
        start = stroff + name
        out[data[start:data.index(b"\0", start)].decode()] = (off, size)
    return out


def patch_rodata(data):
    """Flip the case of the first letter of the first printable string of 16 or more characters in .rodata.
    Returns the new bytes and a description of the change."""
    off, size = elf_sections(data)[".rodata"]
    for m in re.finditer(rb"[ -~]{16,}", data[off:off + size]):
        letters = [i for i, c in enumerate(m.group()) if chr(c).isalpha()]
        if letters:
            pos = off + m.start() + letters[0]
            old = data[pos]
            new = bytes(data[:pos]) + bytes([old ^ 0x20]) + bytes(data[pos + 1:])
            return new, {"section": ".rodata", "offset": pos, "old": chr(old), "new": chr(old ^ 0x20),
                         "string_before": m.group().decode()[:120]}
    raise ValueError("no printable string of 16 characters in .rodata")


def is_elf(path):
    if os.path.islink(path) or not os.path.isfile(path):
        return False
    with open(path, "rb") as f:
        return f.read(4) == b"\x7fELF"


def package_files(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if not (d == root and x == "DEBIAN")]
        for name in files:
            yield os.path.join(d, name)


def update_md5sums(root, path):
    md5 = os.path.join(root, "DEBIAN", "md5sums")
    if not os.path.isfile(md5):
        return
    rel = os.path.relpath(path, root)
    with open(md5, encoding="utf-8") as f:
        lines = f.read().splitlines()
    out = [f"{digest(path, 'md5')}  {rel}" if ln.split("  ", 1)[-1] == rel else ln for ln in lines]
    with open(md5, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def patch_elf(official, out, report, file_glob=None):
    comp = compression(official)
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "root")
        unpack(official, root)
        elves = [p for p in package_files(root) if is_elf(p)
                 and (file_glob is None or fnmatch.fnmatch(os.path.basename(p), file_glob))]
        if not elves:
            raise SystemExit(f"no ELF file{' matching ' + file_glob if file_glob else ''} in {official}")
        target = max(elves, key=lambda p: (os.path.getsize(p), p))
        with open(target, "rb") as f:
            data = f.read()
        before = hashlib.sha256(data).hexdigest()
        new, change = patch_rodata(data)
        mode = os.stat(target).st_mode
        with open(target, "wb") as f:
            f.write(new)
        os.chmod(target, mode)
        update_md5sums(root, target)
        repack(root, out, comp)
        rel = "./" + os.path.relpath(target, root)
    rep = {"method": "patch-elf", "file": rel, "file_sha256_before": before,
           "file_sha256_after": hashlib.sha256(new).hexdigest(), **change,
           "official_sha256": digest(official), "tampered_sha256": digest(out)}
    _write_json(report, rep)
    return rep


def add_postinst(official, out, report):
    comp = compression(official)
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "root")
        unpack(official, root)
        path = os.path.join(root, "DEBIAN", "postinst")
        existed = os.path.isfile(path)
        if existed:
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            lines.insert(1, POSTINST)
            text = "\n".join(lines) + "\n"
        else:
            text = "#!/bin/sh\nset -e\n" + POSTINST + "\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(path, 0o755)
        repack(root, out, comp)
    rep = {"method": "postinst", "file": "./postinst", "postinst_existed": existed, "line": POSTINST,
           "official_sha256": digest(official), "tampered_sha256": digest(out)}
    _write_json(report, rep)
    return rep


def gpg(home, *args, **kw):
    return subprocess.run(["gpg", "--batch", "--homedir", home, "--pinentry-mode", "loopback", "--passphrase", "",
                           *args], check=True, capture_output=True, **kw)


def make_repo(debs, repo, home, uid):
    """A flat apt repository (deb file:<repo> ./) signed with a new key; the public key goes to key.gpg."""
    os.makedirs(repo, exist_ok=True)
    os.makedirs(home, mode=0o700, exist_ok=True)
    gpg(home, "--quick-gen-key", uid, "rsa3072", "sign", "never")
    with open(os.path.join(repo, "key.gpg"), "wb") as f:
        f.write(gpg(home, "--export", uid).stdout)
    stanzas = []
    for deb in debs:
        name = os.path.basename(deb)
        shutil.copy2(deb, os.path.join(repo, name))
        control = subprocess.run(["dpkg-deb", "-f", deb], check=True, capture_output=True, text=True).stdout.rstrip("\n")
        stanzas.append(control + f"\nFilename: ./{name}\nSize: {os.path.getsize(deb)}\nMD5sum: {digest(deb, 'md5')}\n"
                       f"SHA1: {digest(deb, 'sha1')}\nSHA256: {digest(deb)}\n")
    packages = os.path.join(repo, "Packages")
    with open(packages, "w", encoding="utf-8") as f:
        f.write("\n".join(stanzas))
    with open(packages, "rb") as src, open(packages + ".gz", "wb") as dst:
        dst.write(gzip.compress(src.read(), mtime=0))
    lines = ["Origin: ros2-repro-stage4", "Label: ros2-repro stage 4", "Suite: stage4", "Codename: stage4",
             f"Date: {email.utils.formatdate(usegmt=True)}", "Architectures: amd64 all"]
    for field, algo in (("MD5Sum", "md5"), ("SHA256", "sha256")):
        lines.append(f"{field}:")
        for name in ("Packages", "Packages.gz"):
            p = os.path.join(repo, name)
            lines.append(f" {digest(p, algo)} {os.path.getsize(p):>16} {name}")
    release = os.path.join(repo, "Release")
    with open(release, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    gpg(home, "--local-user", uid, "--digest-algo", "SHA512", "--clearsign", "--output",
        os.path.join(repo, "InRelease"), release)
    return {"repo": repo, "packages": [os.path.basename(d) for d in debs]}


def _listing_path(line):
    m = re.search(r"(\./\S*)(?: -> .*)?$", line)
    return m.group(1) if m else line


def differing(report_text):
    """Files that differ in a diffoscope report of two .deb files: files with different content, and files
    that the listings of the inner tar archives show as added, removed or changed in anything but the
    modification time (mode, owner, size). Second value: whether nothing else than modification times
    differs (the same test as rosrepro.verification)."""
    lines = report_text.splitlines()
    files = {m.group(1) for ln in lines if (m := _PATH.match(ln)) and m.group(1) != "./md5sums"}
    other = "Max text output size reached" in report_text
    minus, plus, sections = {}, {}, {}
    for ln in lines:
        m = re.match(r"^((?:│ )*)[├└]── (.*)$", ln)
        if m:
            depth = m.group(1).count("│")
            sections = {k: v for k, v in sections.items() if k < depth}
            sections[depth] = m.group(2)
            if depth >= 1 and not re.match(r"(file list|stat \{\}|data\.tar|control\.tar)", m.group(2)):
                other = True
            continue
        m = re.match(r"^((?:│ )+)([-+])(.*)$", ln)
        # only the listings of the inner tar archives; the outer ar listing (depth 1) shows compressed sizes
        if m and m.group(1).count("│") >= 2 and sections.get(m.group(1).count("│") - 1) == "file list":
            entry = _TS.sub("<mtime>", m.group(3))
            (minus if m.group(2) == "-" else plus)[_listing_path(entry)] = entry
    files |= {p for p in set(minus) | set(plus) if minus.get(p) != plus.get(p)}
    files = sorted(files)
    return files, not files and not other


def diffoscope(a, b, report):
    subprocess.run(["diffoscope", "--text", report, "--max-text-report-size", "2000000",
                    "--exclude-directory-metadata", "no", a, b], capture_output=True, timeout=1800)
    with open(report, encoding="utf-8", errors="replace") as f:
        return f.read()


def read(path, default=None):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except FileNotFoundError:
        return default


def install_result(d):
    """Summary of one install test (the files that install.sh writes)."""
    if not os.path.isdir(d):
        return None
    log = read(os.path.join(d, "update.log"), "")
    rc = lambda name: int(read(os.path.join(d, name), "-1") or -1)  # noqa: E731
    sums = {}
    for ln in (read(os.path.join(d, "installed.sha256"), "") or "").splitlines():
        if "  " in ln:
            h, path = ln.split("  ", 1)
            sums[path] = h
    return {"update_rc": rc("update.rc"), "install_rc": rc("install.rc"),
            "installed_version": read(os.path.join(d, "installed-version")),
            "from_test_repository": "file:/stage4/" in (read(os.path.join(d, "policy.txt"), "") or ""),
            "signature_error": any(s in log for s in ("NO_PUBKEY", "is not signed", "couldn't be verified",
                                                      "Signature by key")),
            "postinst_marker": read(os.path.join(d, "marker.txt")),
            "files_with_marker": [x for x in (read(os.path.join(d, "marker-files.txt"), "") or "").splitlines() if x],
            "installed_sha256": sums}


def verdict(case, official, ours, tampered, out):
    with open(case, encoding="utf-8") as f:
        c = json.load(f)
    deb = c["target"]["deb"]
    h = {"official": digest(official), "ours": digest(ours) if ours and os.path.isfile(ours) else None,
         "tampered": digest(tampered)}
    if h["ours"] is None:
        raise SystemExit("no rebuilt package to compare with")
    t_files, t_mtime = differing(diffoscope(tampered, ours, os.path.join(out, "diffoscope-tampered.txt")))
    o_files, o_mtime = [], True
    if h["official"] != h["ours"]:
        o_files, o_mtime = differing(diffoscope(official, ours, os.path.join(out, "diffoscope-official.txt")))
    with open(os.path.join(out, "tamper.json"), encoding="utf-8") as f:
        tamper = json.load(f)
    trusted = install_result(os.path.join(out, "install-trusted"))
    untrusted = install_result(os.path.join(out, "install-untrusted"))
    payload = None
    if trusted and trusted["install_rc"] == 0:
        if c["method"] == "postinst":
            payload = deb in (trusted["postinst_marker"] or "")
        elif c["method"] == "patch-elf":
            payload = trusted["installed_sha256"].get(tamper["file"][1:]) == tamper["file_sha256_after"]
        else:
            payload = bool(trusted["files_with_marker"])
    for r in (trusted, untrusted):
        if r:
            r.pop("installed_sha256")
    res = {"id": c["id"], "method": c["method"], "deb": deb, "version": c["target"]["version"],
           "attack": c.get("attack"), "sha256": h, "tamper": tamper,
           "control": {"official_equals_ours": h["official"] == h["ours"],
                       "official_same_content": h["official"] == h["ours"] or o_mtime,
                       "official_differing_files": o_files},
           "verifier": {"accepts_bitwise": h["tampered"] == h["ours"],
                        "accepts_same_content": h["tampered"] == h["ours"] or t_mtime,
                        "differing_files": t_files,
                        "same_differing_files_as_official": t_files == o_files},
           "apt": {"trusted_key": trusted, "untrusted_key": untrusted, "payload_installed": payload}}
    _write_json(os.path.join(out, "case.json"), res)
    return res


def _write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("patch-elf")
    p.add_argument("official")
    p.add_argument("out")
    p.add_argument("--report", required=True)
    p.add_argument("--file-glob")
    p = sub.add_parser("postinst")
    p.add_argument("official")
    p.add_argument("out")
    p.add_argument("--report", required=True)
    p = sub.add_parser("repo")
    p.add_argument("debs", nargs="+")
    p.add_argument("--dir", required=True)
    p.add_argument("--gnupghome", required=True)
    p.add_argument("--uid", required=True)
    p = sub.add_parser("verdict")
    for k in ("case", "official", "ours", "tampered", "out"):
        p.add_argument("--" + k, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "patch-elf":
        r = patch_elf(a.official, a.out, a.report, a.file_glob)
    elif a.cmd == "postinst":
        r = add_postinst(a.official, a.out, a.report)
    elif a.cmd == "repo":
        r = make_repo(a.debs, a.dir, a.gnupghome, a.uid)
    else:
        r = verdict(a.case, a.official, a.ours, a.tampered, a.out)
    json.dump(r, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
