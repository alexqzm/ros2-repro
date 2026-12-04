import gzip

from rosrepro import verification

HEAD = ("--- official.deb\n+++ ours.deb\n├── file list\n│ @@ -1,3 +1,3 @@\n"
        "│ --rw-r--r--   0        0        0     4772 2026-02-25 23:27:07.000000 data.tar.zst\n"
        "│ +-rw-r--r--   0        0        0     4762 2026-02-25 23:27:07.000000 data.tar.zst\n"
        "├── data.tar.zst\n│ ├── data.tar\n│ │ ├── file list\n│ │ │ @@ -16,3 +16,3 @@\n")


def test_mtime_only():
    same = HEAD + ("│ │ │ --rw-r--r--   0 root (0) root (0)  160 2026-02-23 15:57:35.000000 ./opt/ros/jazzy/x.sh\n"
                   "│ │ │ +-rw-r--r--   0 root (0) root (0)  160 2026-02-25 23:27:07.000000 ./opt/ros/jazzy/x.sh\n")
    assert verification.mtime_only(same)
    mode = HEAD + ("│ │ │ --rw-r--r--   0 root (0) root (0)  160 2026-02-23 15:57:35.000000 ./opt/ros/jazzy/x.sh\n"
                   "│ │ │ +-rwsr-xr-x   0 root (0) root (0)  160 2026-02-25 23:27:07.000000 ./opt/ros/jazzy/x.sh\n")
    assert not verification.mtime_only(mode)
    content = HEAD + "│ │ ├── ./opt/ros/jazzy/lib/libx.so\n│ │ │ ├── readelf --wide --symbols {}\n"
    assert not verification.mtime_only(content)
    assert not verification.mtime_only(same + "Max text output size reached.\n")


def test_verify_seconds_and_new_builds():
    # two builds: the repeat is taken away; four builds: three repeats
    assert verification.verify_seconds(10, 20, 100, 30, 2) == 100
    assert verification.verify_seconds(10, 20, 200, 30, 4) == 140
    assert verification.new_builds({"a": "1", "b": "2"}, {"a": "1", "b": "3", "c": "1"}) == 2


def test_snapshot_versions(tmp_path):
    p = tmp_path / "Packages.gz"
    with gzip.open(p, "wt", encoding="utf-8") as f:
        f.write("Package: ros-jazzy-a\nVersion: 1.0-1noble.20260101.000000\nDescription: x\n continued\n\n"
                "Package: ros-jazzy-a-dbgsym\nVersion: 1.0-1noble.20260101.000000\n\n"
                "Package: python3-foo\nVersion: 2\n\nPackage: ros-jazzy-b\nVersion: 2.0-1noble.20260102.000000\n")
    assert verification.snapshot_versions(str(p)) == {"ros-jazzy-a": "1.0-1noble.20260101.000000",
                                                       "ros-jazzy-b": "2.0-1noble.20260102.000000"}


def test_levels_and_bootstrap():
    rows = [{"level": "bitwise"}, {"level": "environment"}, {"level": "content"}, {"level": "none"}]
    assert [sum(verification.passes(r, lev) for r in rows) for lev in verification.LEVELS] == [1, 2, 3]
    lo, hi = verification.bootstrap_mean([1.0, 2.0, 3.0, 4.0], reps=2000)
    assert lo <= 2.5 <= hi and (lo, hi) == verification.bootstrap_mean([1.0, 2.0, 3.0, 4.0], reps=2000)
