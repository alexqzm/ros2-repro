"""Parallel download of the packages in an apt-get --print-uris list into the apt cache directory.

snapshot.ubuntu.com serves files slowly, and apt downloads from one host over one connection; this
script uses several threads and checks the hash from the same list (apt checks it again on install).

    python3 prefetch.py <uris.txt> <archives directory> [threads]
"""

import concurrent.futures as cf
import hashlib
import os
import sys
import time
import urllib.request

ALGO = {"SHA512": "sha512", "SHA256": "sha256", "SHA1": "sha1", "MD5Sum": "md5"}


def fetch(line, dest):
    url, name, size, digest = line.split()
    url = url.strip("'")
    algo, _, expected = digest.partition(":")
    path = os.path.join(dest, name)
    for attempt in range(8):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                data = r.read()
            if len(data) != int(size) or hashlib.new(ALGO[algo], data).hexdigest() != expected:
                raise ValueError(f"hash or size mismatch: {name}")
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
            return len(data)
        except Exception as e:      # network errors of the snapshot service: retry
            last = e
            time.sleep(min(60, 2 ** attempt))
    raise RuntimeError(f"{url}: {last}")


def main(argv):
    lines = [ln for ln in open(argv[1], encoding="utf-8").read().splitlines() if ln.startswith("'")]
    dest = argv[2]
    workers = int(argv[3]) if len(argv) > 3 else 16
    os.makedirs(dest, exist_ok=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        total = sum(ex.map(lambda ln: fetch(ln, dest), lines))
    print(f"downloaded {len(lines)} packages, {total / 1e6:.1f} MB in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv)
