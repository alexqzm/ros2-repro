# Raw data

The raw data of the study, kept as the workflows recorded them. Everything under `results/` is
computed from these directories by `rosrepro.check`, `rosrepro.rebuilds`, `rosrepro.verification` and
`rosrepro.tamper` (see the main README).
The study started on the branches `ros2-pilot` and `ros2-data` of
[alexqzm/ardupilot-repro](https://github.com/alexqzm/ardupilot-repro); the run ids in the directory
names of stages 1–3 are GitHub Actions runs of that repository (workflows `ros2-collect` and
`ros2-rebuild`), and the history of these files was carried over with them. New runs of this
repository's `collect` and `rebuild` workflows commit to the same layout; the stage 4 directories come
from runs of this repository's `tamper` workflow.

## `jazzy/<date>-run<run id>/`: stage 1

The output of `python -m rosrepro.collect` from one run of the collect workflow:

- `meta.json`: collection time, URLs, sizes and SHA-256 of every downloaded file, signature checks;
- `keys/ros.key` (main repository key, from rosdistro at HEAD) and `keys/ros-snapshots.gpg`
  (snapshot key from keyserver.ubuntu.com, fingerprint checked);
- `rosdistro/jazzy/<ref>.yaml.gz`: `jazzy/distribution.yaml` at HEAD and at every sync tag;
- `apt/<main|testing>/` and `snapshots/<date>/`: `InRelease` and `binary-<arch>/Packages.gz` of
  packages.ros.org and of every snapshot on snapshots.ros.org;
- `release-tags.json`: `git ls-remote` of all release repositories (tags `release/jazzy/*` and
  `debian/ros-jazzy-*`).

## `jazzy-rebuild/<request>-run<run id>/`: stages 2 and 3

One directory per run of the rebuild workflow:

- `request.json`: the request the run used (see `rebuild/requests/README.md`);
- `results.json`: the `result.json` of every target in one list;
- `<package>/`: the summary of one target: `result.json` (verdict, hashes, timings, environment),
  diffoscope reports (`*.txt`), compressed logs (`prep.log.gz`, `uris.log.gz`, `prefetch.log.gz`,
  `build.log.gz`), `installed.tsv` (packages installed in the build environment), `builddeps.txt`,
  the changelog entry `entry.txt`, the source package `.dsc` with `source.sha256`, where the sources
  came from (`source_from`: `building` or `gbp`), and `run1.buildinfo` and `run2.buildinfo`.

The rebuilt `.deb` packages themselves were kept only as 90-day workflow artifacts.

## `jazzy-tamper/<request>-run<run id>/`: stage 4

One directory per run of the tamper workflow on `main`: `request.json`, `cases.json` (the `case.json` of
every case in one list) and, per case, `case.json` (verdicts of apt and of the verifier), `tamper.json`
(what was changed), the diffoscope reports of the tampered and of the official package against the
rebuild, `verify-result.json` and, for T1, `farm-result.json` (the two pipeline runs), the apt logs of
the install tests (`install-prepare/`, `install-trusted/`, `install-untrusted/`) and the `InRelease`
of the test repository. The tampered packages and the test keys are not kept.

The `pilot-3-*` directories are the trial runs that debugged the pipeline before stage 2; the
results do not use them, except that the README reports the last one (47185428528).
