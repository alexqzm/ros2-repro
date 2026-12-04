import importlib.util
import json
import os
import shutil
import subprocess

import pytest

from rosrepro import tamper as rt

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tamper_tool", os.path.join(HERE, "..", "rebuild", "tamper", "tamper.py"))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

needs_tools = pytest.mark.skipif(not (shutil.which("gcc") and shutil.which("dpkg-deb")), reason="gcc or dpkg-deb missing")


def make_deb(tmp_path, postinst=None):
    root = tmp_path / "pkg"
    lib = root / "opt" / "ros" / "jazzy" / "lib"
    lib.mkdir(parents=True)
    (root / "DEBIAN").mkdir()
    src = tmp_path / "x.c"
    src.write_text('const char *msg(void) { return "Hello from a test library, version one"; }\n')
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(lib / "libx__rosidl_generator_c.so"), str(src)], check=True)
    shutil.copy(lib / "libx__rosidl_generator_c.so", lib / "libbig.so")
    with open(lib / "libbig.so", "ab") as f:
        f.write(b"\0" * 64)
    (root / "DEBIAN" / "control").write_text("Package: ros-jazzy-x\nVersion: 1.0-1noble.20260101.000000\n"
                                             "Architecture: amd64\nMaintainer: t <t@t>\nDescription: test\n")
    if postinst:
        (root / "DEBIAN" / "postinst").write_text(postinst)
        os.chmod(root / "DEBIAN" / "postinst", 0o755)
    sums = subprocess.run(["md5sum", "opt/ros/jazzy/lib/libbig.so", "opt/ros/jazzy/lib/libx__rosidl_generator_c.so"],
                          cwd=root, check=True, capture_output=True, text=True).stdout
    (root / "DEBIAN" / "md5sums").write_text(sums)
    deb = tmp_path / "x.deb"
    subprocess.run(["dpkg-deb", "--root-owner-group", "-Zxz", "-b", str(root), str(deb)], check=True,
                   stdout=subprocess.DEVNULL)
    return str(deb)


@needs_tools
def test_patch_elf(tmp_path):
    deb = make_deb(tmp_path)
    out = str(tmp_path / "t.deb")
    rep = tool.patch_elf(deb, out, str(tmp_path / "r.json"))
    assert rep["file"] == "./opt/ros/jazzy/lib/libbig.so" and (rep["old"], rep["new"]) == ("H", "h")
    assert tool.compression(out) == "xz"
    x = tmp_path / "x"
    subprocess.run(["dpkg-deb", "-R", out, str(x)], check=True)
    assert b"hello from a test library" in (x / "opt/ros/jazzy/lib/libbig.so").read_bytes()
    md5 = subprocess.run(["md5sum", "-c", str(x / "DEBIAN" / "md5sums")], cwd=x, capture_output=True, text=True)
    assert md5.returncode == 0
    rep = tool.patch_elf(deb, str(tmp_path / "t4.deb"), str(tmp_path / "r4.json"), "*__rosidl_generator_c.so")
    assert rep["file"].endswith("libx__rosidl_generator_c.so")


@needs_tools
def test_postinst(tmp_path):
    deb = make_deb(tmp_path, postinst="#!/bin/sh\nset -e\necho original\n")
    out = str(tmp_path / "t.deb")
    rep = tool.add_postinst(deb, out, str(tmp_path / "r.json"))
    assert rep["postinst_existed"]
    text = subprocess.run(["dpkg-deb", "-I", out, "postinst"], check=True, capture_output=True, text=True).stdout
    assert text.splitlines()[:2] == ["#!/bin/sh", tool.POSTINST] and "echo original" in text


@pytest.mark.skipif(not (shutil.which("gcc") and shutil.which("dpkg-deb") and shutil.which("gpgv")),
                    reason="gcc, dpkg-deb or gpgv missing")
def test_repo_signature(tmp_path):
    deb = make_deb(tmp_path)
    tool.make_repo([deb], str(tmp_path / "repo"), str(tmp_path / "g1"), "test key one")
    tool.make_repo([deb], str(tmp_path / "other"), str(tmp_path / "g2"), "test key two")
    key = str(tmp_path / "repo" / "key.gpg")
    good = subprocess.run(["gpgv", "--keyring", key, str(tmp_path / "repo" / "InRelease")], capture_output=True)
    bad = subprocess.run(["gpgv", "--keyring", key, str(tmp_path / "other" / "InRelease")], capture_output=True)
    assert good.returncode == 0 and bad.returncode != 0
    assert "Filename: ./x.deb" in (tmp_path / "repo" / "Packages").read_text()


def test_differing():
    head = ("├── data.tar.zst\n│ ├── data.tar\n│ │ ├── file list\n"
            "│ │ │ --rw-r--r--   0 root (0) root (0)  160 2026-02-23 15:57:35.000000 ./a.sh\n"
            "│ │ │ +-rw-r--r--   0 root (0) root (0)  160 2026-02-25 23:27:07.000000 ./a.sh\n")
    assert tool.differing(head) == ([], True)
    files, same = tool.differing(head + "│ │ ├── ./opt/ros/jazzy/lib/libx.so\n│ │ │ ├── readelf {}\n")
    assert files == ["./opt/ros/jazzy/lib/libx.so"] and not same
    assert tool.differing(head.replace("+-rw-r--r--", "+-rwsr-xr-x")) == (["./a.sh"], False)
    added = ("├── control.tar.zst\n│ ├── control.tar\n│ │ ├── file list\n"
             "│ │ │ +-rwxr-xr-x   0 root (0) root (0)  120 2026-12-04 15:00:00.000000 ./postinst\n")
    assert tool.differing(added) == (["./postinst"], False)
    # lines of a file's own diff (disassembly, hexdump) are not listing entries
    content = ("├── data.tar.zst\n│ ├── data.tar\n│ │ ├── ./opt/ros/jazzy/lib/libx.so\n"
               "│ │ │ ├── objdump --disassemble {}\n│ │ │ │ -\tlea    0x198e(%rip),%rsi\n│ │ │ │ +\tlea    0x1a8e(%rip),%rsi\n"
               "│ │ │ ├── strings --all --bytes=8 {}\n│ │ │ │ -cannot get file size\n│ │ │ │ +Cannot get file size\n")
    assert tool.differing(content) == (["./opt/ros/jazzy/lib/libx.so"], False)


def test_select_is_seeded_and_respects_the_rules():
    pk = []
    for i in range(6):
        pk.append({"deb": f"ros-jazzy-c{i}", "stratum": "compiled", "outcome": "bitwise", "dbgsym": {"x": 1},
                   "determinism": "deterministic"})
    pk += [{"deb": "ros-jazzy-c-slow", "stratum": "compiled", "outcome": "bitwise", "dbgsym": {"x": 1},
            "determinism": "deterministic"},
           {"deb": "ros-jazzy-c-nodbg", "stratum": "compiled", "outcome": "bitwise", "dbgsym": None,
            "determinism": "deterministic"},
           {"deb": "ros-jazzy-p1", "stratum": "python", "outcome": "bitwise", "dbgsym": None, "determinism": "deterministic"},
           {"deb": "ros-jazzy-launch", "stratum": "python", "outcome": "bitwise", "dbgsym": None,
            "determinism": "deterministic"},
           {"deb": "ros-jazzy-i1", "stratum": "interfaces", "outcome": "differs", "dbgsym": None, "determinism": "hashseed"},
           {"deb": "ros-jazzy-i2", "stratum": "interfaces", "outcome": "differs", "dbgsym": None, "determinism": "hashseed"}]
    first = {p["deb"]: 10 for p in pk}
    first["ros-jazzy-c-slow"] = 500
    causes = {"H1-rosidl": {"packages": ["ros-jazzy-i1", "ros-jazzy-i2"]}}
    targets = {p["deb"]: {"deb": p["deb"]} for p in pk}
    a = rt.select(pk, first, causes, targets, "seed")
    assert a == rt.select(pk, first, causes, targets, "seed")
    debs = [c["target"]["deb"] for c in a]
    assert debs[0] != debs[1] and debs[0].startswith("ros-jazzy-c") and debs[1].startswith("ros-jazzy-c")
    assert "ros-jazzy-c-slow" not in debs[:2] and "ros-jazzy-c-nodbg" not in debs[:2]
    assert debs[2] == "ros-jazzy-p1" and debs[3] in ("ros-jazzy-i1", "ros-jazzy-i2")
    assert a[0]["farm_env"] == rt.FARM_ENV and a[3]["file_glob"] == "*__rosidl_generator_c.so"


def test_results_readme():
    case = {"id": "T2", "attack": "A3", "deb": "ros-jazzy-x", "method": "patch-elf", "version": "1",
            "tamper": {"file": "./opt/ros/jazzy/lib/libx.so", "old": "H", "new": "h", "string_before": "Hello there, friend"},
            "control": {"official_equals_ours": True},
            "verifier": {"accepts_bitwise": False, "accepts_same_content": False,
                         "differing_files": ["./opt/ros/jazzy/lib/libx.so"], "same_differing_files_as_official": False},
            "apt": {"trusted_key": {"update_rc": 0, "install_rc": 0}, "payload_installed": True,
                    "untrusted_key": {"update_rc": 100, "install_rc": 100, "signature_error": True}}}
    s = rt.summarize([case], "run1")
    r = s["cases"][0]
    assert r["apt_installs"] and r["apt_refuses_other_key"] and r["localized"] and not r["verifier_accepts_bitwise"]
    text = rt.readme(s)
    assert "| T2 | A3 | ros-jazzy-x |" in text and json.dumps(s)
