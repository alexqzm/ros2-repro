# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the versions follow
[Semantic Versioning](https://semver.org/). Before 1.0 the formats of requests and results may change.

## [Unreleased]

## [0.2.0] — 2026-12-04

Zenodo archive of the release: [doi:10.5281/zenodo.24844782](https://doi.org/10.5281/zenodo.24844782).

Adds what an independent verifier can check and at what cost, and stage 4, tampered packages.

### Added
- Results of stage 4 (run 47405775393, `results/tamper/2026-12-04/`). apt installed all four tampered
  packages signed with a trusted key and refused them under another key. The verifier rejected T1–T3
  and localized each change to the one changed file. In T4 the tampered package differed from the
  rebuild in the same files as the official one.
- Stage 4, tampered packages: the protocol in the README, committed before the run; `rebuild/tamper/`
  (`case.sh`, `install.sh`, `tamper.py`, `payload.h`), the request `rebuild/tamper/request.json` drawn
  by `python -m rosrepro.tamper select`, the debugging request `debug.json`, the `tamper` workflow and
  `rosrepro.tamper results`.
- `rosrepro.verification` and `results/verification/2026-12-04/`: what an independent verifier can check
  today and what it costs, from the stage 3 data. Besides bit-for-bit matches, a package passes "same
  content" when only file modification times differ (213 of 250); the 37 packages whose content differs,
  and which files differ in them; the time and download per package; the new builds between consecutive
  snapshots and the machine time needed to verify them.

### Changed
- `rebuild.sh` passes the target field `farm_env`, and `build.sh` adds it to the environment of the first
  build. The field is empty everywhere except in stage 4, case T1, so earlier runs are unaffected.
- The `tests` workflow also runs for changes of Python files in subdirectories of `rebuild/`.
- The results were regenerated with rosrepro 0.2.0; apart from the version line they are unchanged.
- The README and `data/README.md` name the repository of each run: the runs of stages 1–3 belong to
  ardupilot-repro, those of stage 4 to this repository.

## [0.1.0] — 2026-12-04

Zenodo archive of the release: [doi:10.5281/zenodo.24836655](https://doi.org/10.5281/zenodo.24836655).

First version of the standalone repository. The study began on the branches `ros2-pilot` (code) and
`ros2-data` (raw data) of [alexqzm/ardupilot-repro](https://github.com/alexqzm/ardupilot-repro); both
histories were carried over, and each imported commit names its original.

### Added
- `rosrepro.collect`, `rosrepro.check`: data and results of stage 1, the check of the ROS 2 Jazzy
  archive against the release metadata (data of 2026-12-03).
- `rebuild/` and `rosrepro.rebuilds`: the pipeline that rebuilds official packages of the ROS build
  farm in a restored environment, and the results of stage 2 (sample of 50 packages) and stage 3
  (stratified random sample of 250 packages, with the classes of hidden inputs in `causes.json`).
- `data/`: the raw data of all runs, formerly on the branch `ros2-data`.
- Workflows `collect` (started by hand), `rebuild` (on a change of `rebuild/request.json` or by hand)
  and `tests`; the first two now commit their data to `main` under `data/`.

### Changed
- All descriptions, reports, messages and comments are in English. The results were regenerated with
  rosrepro 0.1.0; apart from the language and the version line, they are the same as those computed
  during the study with rosrepro 0.0.1 and 0.0.2. The stage 2 report gains the share after the
  environment correction, which rosrepro 0.0.1 did not print (43 of 50, as in the README).
- The request files in `rebuild/requests/` keep their original wording, since they are the record
  committed before each run; `rebuild/requests/README.md` translates them.
