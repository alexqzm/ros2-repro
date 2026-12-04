# ros2-repro: can the official ROS 2 binary packages be verified independently?

[![tests](https://github.com/alexqzm/ros2-repro/actions/workflows/tests.yml/badge.svg)](https://github.com/alexqzm/ros2-repro/actions/workflows/tests.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24844782.svg)](https://doi.org/10.5281/zenodo.24844782)

Code, raw data and results of a study of the official ROS 2 Jazzy binary packages for Ubuntu 24.04:
whether the package archive agrees with the release metadata (stage 1), whether an outsider can
rebuild the build farm's packages bit for bit (stages 2 and 3), what such a verifier can check and at
what cost, and whether a rebuild detects tampered packages that apt installs (stage 4). The study continues
[ardupilot-repro](https://github.com/alexqzm/ardupilot-repro)
([doi:10.5281/zenodo.24825752](https://doi.org/10.5281/zenodo.24825752)), which asks the same
questions of the official ArduPilot firmware. It began on the branches `ros2-pilot` and `ros2-data`
of that repository and moved here with its history; the run ids of stages 1–3 below are GitHub Actions
runs of ardupilot-repro, those of stage 4 are runs of this repository.

## Results in brief

- **Archive (stage 1, data of 2026-12-03).** All 22 `InRelease` signatures are valid and every
  snapshot agrees with the rosdistro tag of the same date for 93.6–99.2% of the released packages.
  But 7 of the 27 syncs have no snapshot, the snapshot key expires on 2027-06-01 (before the end of
  Jazzy support in May 2029), and a rosdistro version does not identify a binary package:
  9,690 of 21,172 "package, rosdistro version, architecture" triples were built more than once.
- **Rebuild of a 50-package sample (stage 2).** 40 of 50 packages match the official ones bit for bit
  (80.0%, 95% Wilson interval 67.0–88.8%).
- **Rebuild of a 250-package stratified random sample (stage 3).** 193 of 250 match bit for bit
  (77.2%, Wilson 71.6–82.0%; stratified estimate 77.2%, 73.5–80.9%), and 206 of 250 (82.4%,
  77.2–86.6%) once the ROS environment is corrected. All 57 mismatches are traced to hidden inputs:
  nondeterministic build tools (36: the rosidl code generator and pip), dependency drift (18), the
  build machine's CPU (1) and the farm's wall-clock time in file dates (2).
- **What a verifier can check today.** When files may differ only in their modification times, 213 of
  the 250 packages (85.2%) can be verified; the other 37 differ in a few generated files. Verifying one
  package takes a median of about two minutes on a GitHub-hosted runner.
- **Tampered packages (stage 4).** apt installed four tampered packages signed with a trusted key. An
  independent rebuild rejected the three verifiable ones and pointed to the one changed file in each,
  but in an interface package the tampering hid among the benign rosidl differences.

## Why

- **Same vehicle, second software layer.** ArduPilot talks to ROS 2 through its AP_DDS library; ROS 2
  runs on the companion computer and is usually installed from the binary packages of
  packages.ros.org. The firmware has been checked; the packages had not been.
- **A different supply chain.** ArduPilot builds its firmware on its own server and describes it with
  a manifest. ROS 2 packages are built by the central farm build.ros2.org: the sources come from the
  release repositories (mostly the [ros2-gbp](https://github.com/ros2-gbp) organization), the builds
  run against the staging repository `repo.ros2.org/ubuntu/building` (see `jazzy/release-build.yaml` in
  [ros2/ros_buildfarm_config](https://github.com/ros2/ros_buildfarm_config)), and from there the
  packages reach testing and are periodically synced to the main repository. According to the ROS 2
  documentation, a snapshot on snapshots.ros.org is a copy of the main repository right after a sync,
  and each sync is marked in [rosdistro](https://github.com/ros/rosdistro) with a tag
  `<distribution>/<date>` of the same name.
- **One model, two instances.** The study applies the supply chain model of the ArduPilot study to a
  second instance rather than building a new model.

## Questions

- **Q1 (stage 1).** Does the archive agree with the release metadata: do the snapshots and the main
  repository hold the package versions that rosdistro records at the sync tag; do the release
  repositories have the release tags; does every sync have a snapshot; does one package version
  correspond to one file?
- **Q2 (stage 2).** Do packages rebuilt the way the ros_buildfarm scripts build them match the
  official ones bit for bit?
- **Q3 (stage 3).** Can the build environment be restored? snapshot.ubuntu.com gives the state of
  Ubuntu, but the state of ROS is kept only in the snapshots taken after syncs, while the packages are
  built between syncs, against building.

## Subject

ROS 2 Jazzy Jalisco (LTS, supported until May 2029), Ubuntu 24.04 noble, architectures amd64 and
arm64 (Tier 1). Lyrical Luth is the second data point, after stage 1.

## Stage 1: archive check

### Data

The collector `python -m rosrepro.collect` runs in GitHub Actions (workflow `collect`) and stores:

- rosdistro: the HEAD commit, all `jazzy/<date>` tags with their commits, and `jazzy/distribution.yaml`
  at each of them;
- the main and testing repositories on packages.ros.org: `InRelease` and `Packages.gz` for noble/amd64
  and noble/arm64; the `InRelease` signature is checked with `gpgv` against `ros.key` from rosdistro,
  the hash and size of `Packages.gz` against `InRelease`;
- the snapshots on snapshots.ros.org/jazzy: the list of snapshots and, for each, `InRelease` and
  `Packages.gz` with the same checks; the snapshot key is taken from keyserver.ubuntu.com and checked
  against the fingerprint in the documentation (`4B63 CF8F DE49 746E 98FA 01DD AD19 BAB3 CBF1 25EA`);
- the tags `release/jazzy/*` and `debian/ros-jazzy-*` of all release repositories (`git ls-remote`);
- `meta.json`: collection time, URLs, file hashes and the results of the signature checks.

### Checks

1. **Snapshot against the rosdistro tag of the same date.** For each released package and
   architecture: the version in the snapshot equals the one recorded in rosdistro, is older or newer,
   or the package is missing from the snapshot; separately, the snapshot packages that rosdistro does
   not list at that tag.
2. **Coverage.** Sync tags without snapshots and snapshots without tags; the oldest surviving snapshot
   (the documentation promises to keep snapshots for at least six months).
3. **The main repository now against the last tag and the last snapshot.**
4. **One version, one file.** For each "package, version" pair, how many different `.deb` files
   (by SHA-256) appear in the snapshots, the main repository and testing.
5. **Release tags.** For each "package, version" pair from the rosdistro tags, whether
   `release/jazzy/<package>/<version>` exists in the release repository.

The checks cover the whole population (every package of the distribution); there is no sampling at
this stage.

### Results (data of 2026-12-03)

Data: collect run 47166868238 (2026-12-03, 17:50 UTC), directory `data/jazzy/2026-12-03-run47166868238`;
results and tables: [`results/archive/2026-12-03/`](results/archive/2026-12-03/README.md). All 22
`InRelease` signatures (main, testing and 20 snapshots) are valid and the `Packages.gz` hashes match.

**What agrees.**

- Each snapshot agrees with the rosdistro tag of the same date for 93.6–99.2% of the released
  packages; the rest are mostly packages that failed to build and never reached the snapshot
  (21–90 per snapshot).
- The main repository now equals snapshot 2026-11-16 file for file (2,477 packages on amd64, 2,474 on
  arm64), although its `InRelease` is dated 2026-11-30.
- One version, one file: 54,763 "package, version, architecture" triples, none with two different
  `.deb` files.

**What does not agree.**

1. **Syncs without a snapshot.** There are 27 sync tags and 20 snapshots; seven syncs have no snapshot
   (2024-08-09, 2025-02-10, 2025-03-10, 2025-04-07, 2025-06-29, 2025-09-19, 2025-10-14), so what was
   installed from the main repository between them is not preserved anywhere. The snapshots since the
   first sync (2024-05-23) are still in place.
2. **Expiry of the snapshot key** on 2027-06-01, before the end of Jazzy support (May 2029). If the key
   is not extended, apt will stop accepting every snapshot, as has happened before.
3. **Different versions on amd64 and arm64.** In snapshots 2025-04-30, 2025-11-19 and 2026-01-28, 15, 7
   and 8 packages have different versions on the two architectures: on arm64, rcl, rcl_action,
   rcl_lifecycle, rcl_yaml_param_parser, message_filters, rcpputils, rviz2 and others are older than
   the tag, while in 2025-04-30 rmw_zenoh_cpp and zenoh_cpp_vendor on arm64 are newer than the tag
   (0.2.4 against 0.2.3 in rosdistro). In 2024-07-05, rtabmap is older than the tag on both
   architectures (0.21.5-1 against 0.21.5-2).
4. **Packages in the archive without an entry in rosdistro.** 11 of the 20 snapshots hold packages that
   rosdistro does not list at the tag (up to 13 per snapshot). In 2026-11-16 these are ffw (11
   packages, removed from rosdistro between the tags 2026-10-05 and 2026-11-16), nodl_python (removed
   after 2026-06-18) and nanoflann: commit 48ce271b8 removed it from rosdistro on 2026-08-12 and no tag
   has it, yet it is in every snapshot since 2026-09-11 and in the main repository.
5. **Binary packages without a source tag.** For 19 versions of mola_imu_preintegration,
   mola_navstate_fuse and mola_navstate_fg (1.0.2-2 … 1.4.0-1) the snapshots hold binary packages, but
   mola-release has no `release/jazzy/…` tags. The 70 pairs without a `debian/…` tag never appeared in
   the archive: these are releases the farm did not build.
6. **A rosdistro version does not determine the binary package.** 9,690 of the 21,172 "package,
   rosdistro version, architecture" triples were built more than once, up to 21 times (desktop_full
   and simulation 0.11.0-1, dynamixel_hardware 0.5.0-1, robotiq_controllers 0.0.1-3). Between adjacent
   snapshots, 8.4–100% of the packages (median 75.1%) have a new build with the same rosdistro version.
   This appears to be the rebuilding of dependent packages (`abi_incompatibility_assumed: true` in the
   farm's configuration): a binary package depends not only on its sources but also on the state of
   building when it was built. For stages 2 and 3 this means that the target of a rebuild is a
   specific build (the version with its timestamp), not "the package at version V".

## Stage 2: rebuild

### Method

`rebuild/` repeats the farm's binarydeb jobs, following the source code of
[ros_buildfarm](https://github.com/ros-infrastructure/ros_buildfarm) (templates
`templates/release/deb/binarypkg_create_task.Dockerfile.em` and `binarypkg_task.Dockerfile.em`,
`binarydeb_job.py`, `scripts/release/create_binarydeb_task_generator.py`):

- **sources**: the source package of the same version from `repo.ros2.org/ubuntu/building`; if it is
  no longer there, a new one built from the tag `debian/<package>_<version>_noble` of the release
  repository (`gbp buildpackage -S`, like the sourcedeb job). The snapshots and the main repository
  hold no source packages;
- **timestamp**: the farm adds to `debian/changelog` an entry with the version
  `<version>.<YYYYMMDD.HHMMSS>` and the build date (`append_build_timestamp.py`); here the same entry is
  taken from the official package (`/usr/share/doc/<package>/changelog.Debian.gz`);
- **environment**: as on the farm: `ubuntu:noble`, locales, the `buildfarm` user, python3, git
  python3-yaml, dh-python, ccache, `RTI_NC_LICENSE_ACCEPTED=yes`, `apt-src` and the Build-Depends from
  the `.dsc` with the nocheck profile and without pinned versions, the directory
  `/tmp/binarydeb/<package>-<version>`, `TZ=UTC+00`, `dpkg-buildpackage -b -us -uc -Pnocheck`. The
  differences: the ROS dependencies come from a snapshots.ros.org snapshot instead of building, the
  Ubuntu packages from snapshot.ubuntu.com at the time of the official build (by the timestamp in the
  version), and the base image is the latest dated `ubuntu:noble-YYYYMMDD` no later than that day;
- **comparison**: the SHA-256 of the package and of its `-dbgsym` against the official ones from the
  snapshot, with diffoscope for the differences; a second build from an untouched copy without ccache
  checks determinism, and if it differs from the first, two more builds follow with
  `PYTHONHASHSEED=0`;
- `installed_ros_built_later` in the results counts the ROS packages in our environment that were
  built later than the official package: at zero, the ROS environment is restored exactly (the farm
  built against the same builds).

The `rebuild` workflow runs one matrix job per package of `rebuild/request.json` and commits the
results to `data/jazzy-rebuild/<request name>-run<run id>`.

### Trial run (3 packages, run 47185428528)

rcpputils (C++) and launch (Python) were rebuilt bit for bit, including the `-dbgsym` of rcpputils, and
our two builds matched. std_msgs (interfaces) did not match: `libstd_msgs__rosidl_generator_c.so`
differs, and our two builds differ from each other in the order of `#include` lines in the
`__description.c` files that rosidl generates. This is nondeterminism of the generator; the
environment was restored exactly (`installed_ros_built_later` = 0).

### Sample

The request `jazzy-2026-11-16-n50` (`rebuild/requests/`) was committed before the run: 50 of the 2,464
packages released in rosdistro at the tag `jazzy/2026-11-16` (amd64, without `-dbgsym`), a stratified
random sample with proportional allocation (largest remainder method). Strata by the Depends field:
compiled 1,123 → 23, other 729 → 15, interfaces 386 → 8, python 149 → 3, vendor 77 → 1. The seed is the
SHA-256 of the string `ros2-pilot stage 2: jazzy snapshot 2026-11-16 amd64, n=50`.

### Results (runs of 2026-12-03)

All 50 packages of the sample were built; tables: [`results/rebuild/2026-12-03/`](results/rebuild/2026-12-03/README.md).
For seven packages the source package of that version was no longer in building and had to be built
again from the tag. The first two attempts for these packages failed because of a tool error: the
preparation container lacked debhelper, then dh-python. The retries used the same targets
(`rebuild/requests/jazzy-2026-11-16-n50-gbp*.json`).

- **40 of 50 match bit for bit**: 80.0%, 95% Wilson interval 67.0–88.8%. All 23 C++ packages and 3 Python
  packages match; of the interface packages, 2 of 8.
- **Sources.** All 7 source packages rebuilt from the `debian/…` tag gave the same binary package bit
  for bit: the tags of the release repository are enough to recover the sources.
- **The ten mismatches have three hidden inputs:**
  1. **rosidl nondeterminism (6 packages, all interfaces).** The template
     `rosidl_generator_c/resource/full__description.c.em` on the jazzy branch collects `#include` lines
     in a set (`includes = set()`) and prints them in iteration order, which depends on
     `PYTHONHASHSEED`. With `PYTHONHASHSEED=0` two builds match. Rolling fixed this in commit 95739d5,
     "Deterministic iteration order for reproducible codegen" (#846, 2024-12-10; an `OrderedDict`
     instead of the set); kilted and lyrical have the fix, jazzy does not. One more interface package
     (theora_image_transport) matched the official one by chance: our two builds differed. std_msgs
     failed the same way in the trial run.
  2. **Dependency drift (3 packages whose official builds date from 2026-02-25).** Only the modification
     times of two environment hooks copied from ament_cmake_core differ: in snapshot 2026-11-16,
     ament_cmake_core and 15 more ROS packages were built later than the official package. With the
     environment from snapshot 2026-04-13, the first after the build in which all dependencies are
     older than it, all three match bit for bit (request `jazzy-drift-confirm`). With the snapshot
     chosen this way, 43 of 50 match (86.0%, 73.8–93.0%).
  3. **CPU of the build machine (1 package, mrpt_libposes).** MRPT's CMake compiles with
     `-mtune=native`, so the machine code of its libraries depends on the processor that built it. Our
     two builds on the runner match each other but not the official one.
- **Timestamp.** The farm writes the timestamped package version and the date used for
  SOURCE_DATE_EPOCH into the changelog during the build (`append_build_timestamp.py`). Outside the
  official package (and the Jenkins log) this entry is stored nowhere, and without it no bit-for-bit
  match is possible.

## Stage 3: a sample of 250 packages

### Plan (committed before the run, 2026-12-04)

- **Why.** With 50 packages, stage 2 measured the share of bit-for-bit matches to ±10.9 percentage
  points (half-width of the 95% Wilson interval). For ±5 points at a share of about 80%, about 245
  packages are needed.
- **Sample**: the request `jazzy-2026-11-16-n250` (`rebuild/requests/jazzy-2026-11-16-n250.json`): the
  same population and strata as in stage 2; 250 packages with proportional allocation by the largest
  remainder method: compiled 114, other 74, interfaces 39, python 15, vendor 8. It contains the 50
  packages of stage 2 (field `sample_stage` = 2) and 200 new ones drawn at random from the rest of each
  stratum (`random.Random(seed).sample`; the seed is the SHA-256 of the string
  `ros2-pilot stage 3: jazzy snapshot 2026-11-16 amd64, n=250, extends stage 2 n=50`). A random
  subsample of a stratum together with a random subsample of its remainder is again a random sample of
  the stratum, so the 250 packages form a stratified random sample. The stage 2 sample, drawn again from
  its seed, equals the request `jazzy-2026-11-16-n50`.
- **Protocol**: as in the main run of stage 2: ROS dependencies from snapshot 2026-11-16, Ubuntu
  packages from snapshot.ubuntu.com at the time of the official build, two builds and, if they differ,
  two more with `PYTHONHASHSEED=0`. All 250 packages are built in one run by one version of the
  pipeline; the 50 packages of stage 2 also show whether the pipeline repeats its verdicts.
- **Measures.** The primary measure is the share of packages (without `-dbgsym`) that match the
  official ones bit for bit, with a 95% Wilson interval. With proportional allocation it nearly equals
  the stratified estimate with stratum weights N_h/N; both are computed. By stratum: shares with
  Wilson intervals, without hypothesis tests. The secondary measure is the share after environment
  correction: every differing package with `installed_ros_built_later` > 0 is rebuilt against the
  first snapshot after the official build that holds the same build of the package and in which all
  its ROS dependencies were built before it (like `jazzy-drift-confirm`); if there is no such snapshot,
  the package stays a mismatch.
- **Pipeline failures** (tool error, lack of disk space, time limit) are not results of the
  comparison: such packages are rebuilt after the fix with the same targets, and the fix is described
  here.
- **Workflow changes** for 250 jobs: a job limit of 355 minutes instead of 150 (gtsam, eigenpy, the
  Gazebo vendor packages); runner directories the build does not need (Android SDK, .NET, GHC, CodeQL)
  are deleted in the background, which does not affect the result since the build runs in a container;
  the summary of each package is uploaded as a separate small artifact `meta-<package>`, and the
  collect job gathers only these.

### Course of the run

- **Main run**: `jazzy-2026-11-16-n250`, GitHub Actions run 47210563918 (2026-12-03, 21:48 UTC). 245 of
  the 250 jobs finished, with no build failures. The jobs of 5 targets (crazyflie_server_py,
  etsi_its_spatem_ts_msgs, robot_localization, ros_babel_fish, tobas_tile_proxy) hung for 2–3 hours
  while installing diffoscope with apt; for the other 245 this step took a median of 18 s and at most
  94 s. The run was cancelled on 2026-12-04 at 02:33 UTC, and collect gathered the 245 results.
- **Pipeline failures**: the 5 targets were retried with the request `jazzy-2026-11-16-n250-rerun`
  (the same targets). In the workflow, the diffoscope step is now limited to 20 minutes with retries,
  and the deletion of runner directories was moved after it, so that it does not overlap with apt.
- **Environment correction**: 18 differing packages have `installed_ros_built_later` > 0. For 13 of
  them the protocol's rule finds a snapshot (2026-04-13, 2026-06-18, 2026-09-11); they were rebuilt
  with the request `jazzy-n250-drift-confirm`. For the 5 tobas packages (built on 2026-10-19) there is
  no such snapshot: the next snapshot after the build is 2026-11-16, and in it 16 dependencies were
  built later. Under the protocol they stay mismatches.

Composition of the sample: 159 of the 250 packages have a `-dbgsym`; for 202 the rosdistro version at
HEAD is the same as at the tag (so the source package is probably still in building), and for the
other 48 the sources were expected to come from the `debian/…` tag. The official builds date from
2026-02-24 to 2026-11-10, 192 of them from November 2026.

### Results (runs of 2026-12-03 and 2026-12-04)

All 250 packages were built: 245 in the main run and 5 in the retry; no build failed. Tables and the
labels of the mismatches: [`results/rebuild/2026-12-04/`](results/rebuild/2026-12-04/README.md). No
package matched while its `-dbgsym` did not, so the share of matching packages (without `-dbgsym`)
equals the share reproducible bit for bit.

- **193 of 250 match bit for bit**: 77.2%, 95% Wilson interval 71.6–82.0%. The stratified estimate is
  77.2%, 73.5–80.9% (normal approximation with the finite population correction). Of the 159 packages
  with a `-dbgsym`, 114 match in it too.
- **By stratum:**

  | Stratum | Matched | Share | Wilson interval |
  |---|---|---|---|
  | compiled | 106 of 114 | 93.0% | 86.8–96.4% |
  | other | 62 of 74 | 83.8% | 73.8–90.5% |
  | python | 15 of 15 | 100% | 79.6–100% |
  | vendor | 4 of 8 | 50.0% | 21.5–78.5% |
  | interfaces | 6 of 39 | 15.4% | 7.2–29.7% |

- **With the environment corrected, 206 of 250** (82.4%, 77.2–86.6%): all 13 confirming rebuilds match
  bit for bit.
- **Repeatability of the pipeline.** All 50 packages of stage 2 were built again. For 43 our build is
  bit for bit the same as in stage 2; the other 7 are packages with rosidl nondeterminism. One verdict
  changed, for theora_image_transport: in stage 2 it matched the official package by chance.
- **57 mismatches, all traced to hidden inputs** (`causes.json`):

  | Class | Packages | Mechanism and evidence |
  |---|---|---|
  | H1, rosidl | 34 (32 interfaces, 2 compiled) | the set iteration order in the code generator's template depends on `PYTHONHASHSEED`: our two builds differ, the two with `PYTHONHASHSEED=0` match |
  | H1, rosidl, probable | 1 (open_sound_control_msgs) | our two builds match each other; only the rosidl_generator_c library differs from the official one (Build ID and debuglink) |
  | H1, pip | 1 (mvsim) | the `.pyc` files record the random name of a temporary `pip-target-…` directory; all four of our builds differ, including those with `PYTHONHASHSEED=0` |
  | H2, dependency drift | 13 | only the timestamps of the hook files `ament_prefix_path.sh` and `path.sh` from ament_cmake_core differ; a rebuild against a snapshot in which all ROS dependencies were built before the official build matches bit for bit |
  | H2, no snapshot | 5 (tobas) | the same two files; the packages were built on 2026-10-19, the nearest snapshot is 2026-11-16, and in it 16 dependencies were built later, so there is no way to check |
  | H3, build machine | 1 (mrpt_libposes) | `-mtune=native` in MRPT's CMake, as in stage 2 |
  | H4, farm time | 2 (gtsam, audio_common) | a file modification date that the build timestamp does not clamp (below) |

- **H4, a new hidden input: the farm's wall-clock time in file modification dates.** The farm clamps
  file dates to the build timestamp, but files modified before it keep the farm's real time.
  - gtsam: the header `Pose2.h` is modified by the patch `debian-changes-4.2.0-4noble` when the source
    package is unpacked. On the farm this happened at 05:53:19, one second before the timestamp
    (05:53:20), so the file kept the farm's date; our unpacking comes after the timestamp, and the date
    is clamped to 05:53:20.
  - audio_common: the date of the changelog entry of the source package (2026-09-24 07:00) is later than
    the time the farm built that source package (2026-09-21 00:35:50; the release tag's commit is from
    2026-09-16). So the date of `debian/copyright` from that build is not clamped and reached the binary
    package. The source package of this version is no longer in building; we rebuilt it from the tag
    and got 2026-09-24 07:00:00.
- **A gap in the snapshots makes a package unverifiable.** The five tobas packages differ by the same
  drift as the 13 confirmed ones, but there is no snapshot with the environment at the time of their
  build. A gap in the archive (stage 1) thus turns directly into packages that an independent verifier
  cannot check.

### What a verifier can check, and at what cost

Computed from the stage 3 data by `rosrepro.verification`:
[`results/verification/2026-12-04/`](results/verification/2026-12-04/README.md).

- **Three levels of verification.** Bit for bit: 193 of 250 (77.2%). With the environment corrected:
  206 (82.4%). With the same content, where only file modification times differ: 213 (85.2%, Wilson
  80.3–89.1%; stratified estimate 85.1%, 82.9–87.4%). A modification time carries no code, so the third
  level is as strong as the first against code injection, and it also covers the 5 tobas packages and
  the 2 H4 packages, for which no environment correction exists.
- **What stays unverifiable.** 37 packages (14.8%) differ in content; in the population that is about
  366 of 2,464 packages (310–422). 36 of them are H1 (35 rosidl, 1 pip) and one is H3. In these packages
  only a few files differ (median 3, at most 53): the generated sources and the generator library for
  rosidl, the `.pyc` files for mvsim and two libraries for mrpt_libposes. Every other file matches;
  the report for mrpt_libposes was cut at diffoscope's 2 MB limit, so it may hide further files.
- **Cost.** Verifying one package took a median of 128 s on a GitHub-hosted runner (quartiles 93 and
  198 s; mean 193 s, bootstrap 95% interval 166–223 s), and at most 35 minutes (gtsam). The farm
  published 341–2,254 new builds between consecutive snapshots (median 1,455). Checking the last
  interval would take about 121 machine-hours (104–140), about 6 hours with 20 jobs in parallel; the
  whole distribution, about 132 machine-hours. With a shared package cache, the 250 build environments
  need 1.9 GB of distinct packages instead of 62 GB.

## Stage 4: tampered packages

### Protocol (committed before the run, 2026-12-04)

- **Question (RQ4).** A tampered package reaches the user with a valid signature. Does apt install it,
  does an independent rebuild reject it, and does the comparison show where the package was changed?
  For a package in the blind spot, can the verifier tell the tampering from the benign mismatch?
- **Cases.** One package each, drawn from the stage 3 sample (`rebuild/tamper/request.json`):

  | Case | Attack (threat model) | Change | Pool |
  |---|---|---|---|
  | T1 | A1: compromised build farm | the farm builds the published sources, but its C and C++ compilers include `rebuild/tamper/payload.h` (`DEB_CFLAGS_APPEND`, `DEB_CXXFLAGS_APPEND`), which puts a marker string into every object file | compiled, bit for bit in stage 3 with its `-dbgsym`, deterministic |
  | T2 | A3: substitution in building or at a sync | in the official package, the first letter of the first printable string of 16 or more characters in `.rodata` of the largest ELF file changes case; `md5sums` is updated and the package repacked | as T1 |
  | T3 | A2: stolen signing key, package served from a mirror | the official package gets a `postinst` line that writes a marker file (before the existing script, if any) | python, bit for bit in stage 3 |
  | T4 | A3 on a package in the blind spot | as T2, in the `*__rosidl_generator_c.so` library, which differs from the rebuild even without tampering | interfaces, class H1-rosidl |

- **Selection.** Candidates with a first build of at most 120 s in stage 3, without the three packages
  used for debugging (rcpputils, launch, std_msgs). For each case the candidates, in alphabetical order,
  are shuffled with `random.Random(f"{seed}:{case}")`, where the seed is the SHA-256 of the string
  `ros2-repro stage 4: tampered packages, jazzy snapshot 2026-11-16 amd64`, and the case takes the first
  package (T2 skips the package of T1): T1 class_loader (of 85 candidates), T2 demo_nodes_cpp_native (of
  85), T3 ros2ai (of 14), T4 kartech_linear_actuator_msgs (of 27). The next two packages of each order
  are fallbacks: they are used only if the change cannot be applied or the pipeline fails for a reason
  not tied to the case (the stage 3 rule), never because of a verdict. `python -m rosrepro.tamper
  select` draws the cases again.
- **Procedure**, one GitHub Actions job per case (`rebuild/tamper/case.sh`):
  1. The verifier rebuilds the package from the published sources with the stage 3 pipeline (one
     build, ROS dependencies from snapshot 2026-11-16).
  2. The tampered package is made; for T1, by a second run of the pipeline with the compiler flags.
  3. A test repository holds the tampered package and the official ROS packages it depends on
     (downloaded from snapshot 2026-11-16) and is signed with a new key. In a container with Ubuntu from
     snapshot.ubuntu.com (2026-11-17) and this repository as the only source of ROS packages, apt trusts
     the new key and installs the package. A copy of the repository signed with another key must be
     refused.
  4. The verifier compares the package from the test repository with its rebuild, bit for bit and at
     the content level of `rosrepro.verification`, with diffoscope.
- **Measures** (yes or no for each case):
  - apt installs the tampered package, and the payload is on the system (T1: the marker string in the
    installed files; T2 and T4: the installed file has the hash of the patched one; T3: the marker file
    written by `postinst`);
  - apt refuses the copy signed with another key;
  - the verifier rejects the tampered package, bit for bit and at the content level;
  - the comparison localizes the change: the files that differ between the tampered package and the
    rebuild are exactly the changed ones (T2 and T4: the patched file; T3: `postinst`; T1: ELF files
    only);
  - T4: whether the same files differ for the tampered package as for the official one; if so, a
    file-level comparison cannot tell the tampering from the benign mismatch;
  - control: the official packages of T1–T3 equal the rebuild.
- **Expectations, stated before the run.** apt installs all four tampered packages and refuses the
  other key; the verifier rejects T1–T3 and localizes each change; in T4 the same files differ as for
  the official package.
- **Safety.** The payloads are inert: a marker string, one changed letter in a string constant, a
  marker file. The tampered packages and the test keys exist only inside the job and are not uploaded;
  the data keep hashes, diffoscope reports and apt logs.
- **Debugging.** On a pull request the workflow runs `rebuild/tamper/debug.json` (rcpputils, launch and
  std_msgs from the pilot request) and commits nothing; the request above runs only on `main`.

### Results (run of 2026-12-04)

Run 47405775393 on `main` (2026-12-04, 19:12 UTC): all four cases went through at the first attempt,
with no fallback. Data: `data/jazzy-tamper/jazzy-tamper-2026-12-run47405775393`; table:
[`results/tamper/2026-12-04/`](results/tamper/2026-12-04/README.md). Before it, the pipeline was
debugged on the pull request with the debugging request (runs 47369626846, 47377569501 and
47401168438); the fixes are in the history of pull request #3. Every expectation stated before the run
held.

- **apt installed all four tampered packages** from the repository signed with the trusted key, and
  the payload was on the system: the marker string in the installed `libclass_loader.so` (T1), the
  patched `libtalker_native.so` with 'v' → 'V' in "vector::_M_realloc_insert" (T2), the marker file
  written by the `postinst` added to ros2ai (T3), and the patched generator library of
  kartech_linear_actuator_msgs (T4). The copy signed with another key was refused in all four cases
  (`NO_PUBKEY`). The signature check works; it only cannot tell who built the package.
- **The verifier rejected T1–T3 and localized each change.** The official packages of these cases
  equal their rebuilds bit for bit, and each tampered package differs from its rebuild in exactly one
  file, the changed one: `libclass_loader.so`, `libtalker_native.so`, `postinst`.
- **T4 shows the blind spot.** The tampered package differs from the rebuild in the same three files as
  the official package: two generated `__description.c` files and the generator library. A comparison
  of packages or files cannot tell this tampering from the benign rosidl mismatch; only an inspection of
  what differs inside those files, or the rosidl fix (#846), can.

## Stages 2–3: the initial plan (before stage 2)

- A stratified sample of about 50 packages: C++ (ament_cmake), Python (ament_python), interface
  packages with code generated by rosidl, vendor packages with third-party libraries; each stratum's
  share as in the distribution. The sample is fixed before the run, as in the ArduPilot study.
- A rebuild with the script `generate_release_script.py` in Docker on a GitHub Actions runner, a
  comparison with the official `.deb` through diffoscope, and a classification of the differences.
- Candidate hidden inputs are checked, not assumed: the build path (rcutils logging macros expand
  `__FILE__`), the state of the dependencies in building at build time, the timestamp in the package
  version, generated code.
- The environment: snapshot.ubuntu.com for Ubuntu, snapshots.ros.org for ROS; whether `.buildinfo`
  files are published.

## Repository layout

| Path | Contents |
|---|---|
| `rosrepro/` | Python package: `collect` (stage 1 data), `check` (stage 1 results), `rebuilds` (stage 2–3 results), `verification` (levels of verification and cost), `tamper` (stage 4 cases and results), with `apt`, `archive` and `debver` |
| `rebuild/` | the rebuild pipeline: `rebuild.sh` (host), `prep.sh` and `build.sh` (containers), `builddeps.py`, `prefetch.py`, `result.py`, the repository keys in `keys/`, the current `request.json` and all requests in [`requests/`](rebuild/requests/README.md); stage 4 in `tamper/` (`case.sh`, `install.sh`, `tamper.py`, `payload.h`, `request.json`, `debug.json`) |
| `data/` | raw data recorded by the workflows ([`data/README.md`](data/README.md)) |
| `results/` | results computed from `data/`: `archive/2026-12-03` (stage 1), `rebuild/2026-12-03` (stage 2), `rebuild/2026-12-04` (stage 3), `verification/2026-12-04` (what a verifier can check, and at what cost), `tamper/2026-12-04` (stage 4) |
| `tests/` | unit tests |
| `.github/workflows/` | `collect` (stage 1 data), `rebuild` (stages 2–3), `tamper` (stage 4), `tests` |

## Reproducing the results

The results are computed offline from `data/`. You need Python 3.11 (the version used in CI) with
PyYAML; the tests also need pytest. From the repository root:

```bash
# stage 1
python -m rosrepro.check --data data/jazzy/2026-12-03-run47166868238 --out results/archive/2026-12-03
# stage 2
R=data/jazzy-rebuild
python -m rosrepro.rebuilds --results $R/jazzy-2026-11-16-n50-run47187593983 \
    --results $R/jazzy-2026-11-16-n50-gbp-run47197581716 --results $R/jazzy-2026-11-16-n50-gbp2-run47201324031 \
    --confirm $R/jazzy-drift-confirm-run47197911030 --title "sample jazzy-2026-11-16-n50" --out results/rebuild/2026-12-03
# stage 3 (the labels of the mismatches are in results/rebuild/2026-12-04/causes.json)
python -m rosrepro.rebuilds --results $R/jazzy-2026-11-16-n250-run47210563918 \
    --results $R/jazzy-2026-11-16-n250-rerun-run47253213734 --confirm $R/jazzy-n250-drift-confirm-run47253232888 \
    --stage 3 --request rebuild/requests/jazzy-2026-11-16-n250.json --causes results/rebuild/2026-12-04/causes.json \
    --title "sample jazzy-2026-11-16-n250" --out results/rebuild/2026-12-04
# what a verifier can check, and at what cost
python -m rosrepro.verification --results $R/jazzy-2026-11-16-n250-run47210563918 \
    --results $R/jazzy-2026-11-16-n250-rerun-run47253213734 --confirm $R/jazzy-n250-drift-confirm-run47253232888 \
    --causes results/rebuild/2026-12-04/causes.json --request rebuild/requests/jazzy-2026-11-16-n250.json \
    --snapshots data/jazzy/2026-12-03-run47166868238/snapshots --title "sample jazzy-2026-11-16-n250" \
    --out results/verification/2026-12-04
# stage 4
python -m rosrepro.tamper results --data data/jazzy-tamper/jazzy-tamper-2026-12-run47405775393 \
    --out results/tamper/2026-12-04
# tests
python -m pytest -q tests
```

These commands rewrite the files in `results/` byte for byte; `git status` shows no change afterwards.

## Running the pipelines

- **Stage 1 data.** `python -m rosrepro.collect --distro jazzy --codename noble --arch amd64 --arch arm64 --out <dir>`
  needs the network, `git`, `gpg` and `gpgv`. In CI, start the `collect` workflow by hand; it commits
  the data to `data/jazzy/<date>-run<run id>` (about 50 MB per run).
- **Rebuilds.** `bash rebuild/rebuild.sh <target.json> <directory>` needs docker, jq, curl, dpkg-deb
  and python3, and diffoscope to analyse differences. A target is one entry of a request merged with
  the request's common fields, as the workflow does it:

  ```bash
  jq --arg d ros-jazzy-urg-c '. as $r | ($r.targets[] | select(.deb == $d))
    + {snapshot: $r.snapshot, distro: $r.distro, codename: $r.codename, arch: $r.arch, repeat: $r.repeat}' \
    rebuild/request.json > target.json
  ```

  In CI, the `rebuild` workflow starts on a push to `main` that changes `rebuild/request.json`, or by
  hand; it rebuilds every target of the request and commits the summaries to
  `data/jazzy-rebuild/<request name>-run<run id>`. Write a new request as a new file in
  `rebuild/requests/`, copy it to `rebuild/request.json` and commit both before the run.
- **Tampered packages (stage 4).** `bash rebuild/tamper/case.sh <case.json> <directory>` needs, in
  addition, gpg. In CI, the `tamper` workflow starts on a push to `main` that changes
  `rebuild/tamper/request.json`, or by hand, and commits the summaries to
  `data/jazzy-tamper/<request name>-run<run id>`; on a pull request it runs `rebuild/tamper/debug.json`.
- The workflows that commit data push to `main` with the workflow's `GITHUB_TOKEN`, so `main` must
  accept pushes from GitHub Actions.

## Citation and license

Cite the repository with the metadata in [`CITATION.cff`](CITATION.cff). Release 0.2.0 is archived on Zenodo as
[doi:10.5281/zenodo.24844782](https://doi.org/10.5281/zenodo.24844782); release 0.1.0, which has stages 1–3 but not the analysis
of what a verifier can check or stage 4, as [doi:10.5281/zenodo.24836655](https://doi.org/10.5281/zenodo.24836655). The code, the results and the
build records are released under the Apache License 2.0 ([`LICENSE`](LICENSE)). The copies of public ROS
metadata under `data/` (package indexes, rosdistro files, keys) remain under the terms of their sources.
