# Rebuild requests

A request lists the official packages that one run of the `rebuild` workflow rebuilds and compares.
The workflow reads `rebuild/request.json`; each run stores the copy it used in
`data/jazzy-rebuild/<name>-run<run id>/request.json`. This directory keeps every request of
stages 2 and 3, and `rebuild/request.json` is the last one (`jazzy-n250-drift-confirm`).

The requests are kept byte for byte as they were committed before their runs: they are the
pre-registered record of the samples and of the protocol, and the git history dates them. Their
free-text fields were written in Russian; English translations are given below.

## Fields

- `name`, `created`; `distro`, `codename`, `arch`; `snapshot`: the snapshots.ros.org snapshot that
  holds the official packages and, unless a target overrides it, the ROS environment of the build;
  `repeat`: build twice and, if the two builds differ, twice more with `PYTHONHASHSEED=0`.
- `targets[]`: `deb`, `version` (with the farm's build timestamp), `filename`, `sha256` and `size` of
  the official package in the snapshot and the same for its `dbgsym`; `rosdistro_version`,
  `release_url`, `repo`, `package`; `stratum`; `same_version_at_head` (the rosdistro version at HEAD
  equals the one at the tag, so the source package is probably still in building); `sample_stage`
  (2 for the stage 2 sample, 3 for the packages added in stage 3); `ros_snapshot` (another snapshot
  for the ROS environment, used to correct dependency drift).
- `sampling`: the population, the strata, the allocation and the seed. The seed is the SHA-256 of
  `seed_text`, so anyone can draw the sample again.

## Requests and runs

The run ids are GitHub Actions runs of [alexqzm/ardupilot-repro](https://github.com/alexqzm/ardupilot-repro),
where the study started (workflow `ros2-rebuild`).

| Request | Created | Targets | Purpose | Runs |
|---|---|---|---|---|
| `pilot-3` | 2026-12-03 | 3 | pipeline debugging: one C++, one Python and one interface package (only in `data/`) | 47172853966, 47173742023, 47179845732, 47185428528 |
| `jazzy-2026-11-16-n50` | 2026-12-03 | 50 | stage 2 sample | 47187593983 |
| `jazzy-2026-11-16-n50-gbp` | 2026-12-03 | 7 | stage 2: retry of tool failures | 47197581716 |
| `jazzy-2026-11-16-n50-gbp2` | 2026-12-03 | 2 | stage 2: retry of tool failures | 47201324031 |
| `jazzy-drift-confirm` | 2026-12-03 | 3 | stage 2: check of dependency drift | 47197911030 |
| `jazzy-2026-11-16-n250` | 2026-12-04 | 250 | stage 3 sample | 47210563918 |
| `jazzy-2026-11-16-n250-rerun` | 2026-12-04 | 5 | stage 3: retry of pipeline failures | 47253213734 |
| `jazzy-n250-drift-confirm` | 2026-12-04 | 13 | stage 3: environment correction | 47253232888 |

## Translations of the free-text fields

**`note`**

- `pilot-3`: pipeline debugging: one C++, one Python and one interface package.
- `jazzy-2026-11-16-n50`: stratified random sample, proportional allocation by the largest remainder
  method.
- `jazzy-2026-11-16-n50-gbp`: retry of the packages of sample jazzy-2026-11-16-n50 that were not built
  in run 47187593983 because of a tool error: debhelper was missing for building the source package
  from the tag.
- `jazzy-2026-11-16-n50-gbp2`: retry of two Python packages of sample jazzy-2026-11-16-n50 that were not
  built in run 47197581716 either: dh-python was missing for building the source package from the tag
  (the image of the farm's sourcedeb job has it).
- `jazzy-drift-confirm`: check: three packages of the n50 sample that did not match because of
  dependency drift (in the environment from snapshot 2026-11-16, 16 ROS packages were built later than
  the official package) are rebuilt against snapshot 2026-04-13, the first one after the official build
  that holds the same build of the package and in which all ROS dependencies were built before it.
- `jazzy-2026-11-16-n250`: stage 3: stratified random sample of 250 packages: the 50 packages of
  stage 2 (request jazzy-2026-11-16-n50) and 200 new ones drawn at random from the rest of each stratum;
  all 250 are rebuilt in one run by one pipeline.
- `jazzy-2026-11-16-n250-rerun`: stage 3, retry of pipeline failures under the protocol (the stage 3
  section of the README): the jobs of these 5 targets of request jazzy-2026-11-16-n250 hung for 2-3 hours
  while installing diffoscope (apt); run 47210563918 was cancelled so that collect could gather the other
  245; the targets are the same, unchanged.
- `jazzy-n250-drift-confirm`: stage 3, environment correction under the protocol (the stage 3 section of
  the README): the differing packages of the n250 sample with `installed_ros_built_later` > 0 are rebuilt
  against the first snapshot after the official build that holds the same build of the package and in
  which all its ROS dependencies (according to `installed.tsv` of run 47210563918) were built before it.

**`sampling.population`**: the ros-jazzy-* packages of snapshot 2026-11-16 (amd64) released in rosdistro
at tag jazzy/2026-11-16, without -dbgsym.

**`sampling.strata_rule`**: vendor: the name contains `vendor`; interfaces: Depends contains
ros-jazzy-rosidl-default-runtime or rosidl-typesupport; compiled: Depends contains libc6, libstdc++6 or
libgcc-s1; python: Depends contains python3; other: the rest.

**`sampling.method`**

- Stage 2: `random.Random(seed).sample(sorted(names), k)` per stratum, strata in alphabetical order.
- Stage 3: the stage 2 sample plus, per stratum in alphabetical order,
  `random.Random(seed).sample(rest of the stratum in alphabetical order, n_h(250) - n_h(50))`; the
  allocation of 250 uses the largest remainder method.
