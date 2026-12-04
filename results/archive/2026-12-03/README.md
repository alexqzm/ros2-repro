# Stage 1: check of the ROS 2 Jazzy archive (data of 2026-12-03)

Data: collect run 47166868238, directory `data/jazzy/2026-12-03-run47166868238`; collected 2026-12-03T17:50:11Z. rosdistro: HEAD `4158d0404569`, last tag `jazzy/2026-11-16`. Computed with `python -m rosrepro.check` (rosrepro 0.1.0).

InRelease signatures checked: 22, all valid: yes; Packages.gz hashes match InRelease: yes. The key of the main repository `C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654` is valid until 2030-06-01, the snapshot key `4B63CF8FDE49746E98FA01DDAD19BAB3CBF125EA` until 2027-06-01.

## Summary

- Syncs (rosdistro tags): 27, snapshots: 20; syncs without a snapshot (7): 2024-08-09, 2025-02-10, 2025-03-10, 2025-04-07, 2025-06-29, 2025-09-19, 2025-10-14; snapshots without a tag: 0.
- Snapshot against the tag of the same date: 93.6–99.2% of the released packages match; missing from the snapshot: 21–90 packages; versions older or newer than the tag in the snapshots 2024-07-05, 2025-04-30, 2025-11-19, 2026-01-28; snapshot packages missing from rosdistro at the tag in 11 snapshots.
- Different versions on amd64 and arm64 in one snapshot: 2025-04-30: 15, 2025-11-19: 7, 2026-01-28: 8.
- Main repository against snapshot 2026-11-16 (file by file, by version and SHA-256): amd64: 2477 and 2477 packages, only in main 0, only in the snapshot 0; arm64: 2474 and 2474 packages, only in main 0, only in the snapshot 0.
- One version, one file: 54763 "package, version, architecture" triples, 0 with several files.
- Builds of one rosdistro version: 21172 "package, rosdistro version, architecture" triples, 9690 built more than once, at most 21 builds.
- Release tags: 11886 "package, version" pairs; no_debian_tag: 70, no_release_tag: 22, ok: 11794; without a tag but with binary packages in the archive: 19 (mola).

## Snapshots, main repository and testing against rosdistro

| Source | Compared with | Arch | Released | Match | % | Older | Newer | Missing | Extra |
|---|---|---|---|---|---|---|---|---|---|
| snapshot:2024-05-23 | 2024-05-23 | amd64 | 1151 | 1081 | 93.9 | 0 | 0 | 70 | 0 |
| snapshot:2024-05-23 | 2024-05-23 | arm64 | 1151 | 1078 | 93.7 | 0 | 0 | 73 | 0 |
| snapshot:2024-06-18 | 2024-06-18 | amd64 | 1199 | 1125 | 93.8 | 0 | 0 | 74 | 0 |
| snapshot:2024-06-18 | 2024-06-18 | arm64 | 1199 | 1122 | 93.6 | 0 | 0 | 77 | 0 |
| snapshot:2024-07-05 | 2024-07-05 | amd64 | 1264 | 1191 | 94.2 | 1 | 0 | 72 | 0 |
| snapshot:2024-07-05 | 2024-07-05 | arm64 | 1264 | 1188 | 94.0 | 1 | 0 | 75 | 0 |
| snapshot:2024-07-23 | 2024-07-23 | amd64 | 1288 | 1232 | 95.7 | 0 | 0 | 56 | 1 |
| snapshot:2024-07-23 | 2024-07-23 | arm64 | 1288 | 1229 | 95.4 | 0 | 0 | 59 | 1 |
| snapshot:2024-08-26 | 2024-08-26 | amd64 | 1336 | 1299 | 97.2 | 0 | 0 | 37 | 2 |
| snapshot:2024-08-26 | 2024-08-26 | arm64 | 1336 | 1299 | 97.2 | 0 | 0 | 37 | 2 |
| snapshot:2024-09-19 | 2024-09-19 | amd64 | 1367 | 1326 | 97.0 | 0 | 0 | 41 | 1 |
| snapshot:2024-09-19 | 2024-09-19 | arm64 | 1367 | 1325 | 96.9 | 0 | 0 | 42 | 1 |
| snapshot:2024-10-18 | 2024-10-18 | amd64 | 1409 | 1369 | 97.2 | 0 | 0 | 40 | 1 |
| snapshot:2024-10-18 | 2024-10-18 | arm64 | 1409 | 1364 | 96.8 | 0 | 0 | 45 | 1 |
| snapshot:2024-11-21 | 2024-11-21 | amd64 | 1433 | 1394 | 97.3 | 0 | 0 | 39 | 1 |
| snapshot:2024-11-21 | 2024-11-21 | arm64 | 1433 | 1390 | 97.0 | 0 | 0 | 43 | 1 |
| snapshot:2024-12-23 | 2024-12-23 | amd64 | 1486 | 1456 | 98.0 | 0 | 0 | 30 | 0 |
| snapshot:2024-12-23 | 2024-12-23 | arm64 | 1486 | 1452 | 97.7 | 0 | 0 | 34 | 0 |
| snapshot:2025-01-20 | 2025-01-20 | amd64 | 1514 | 1488 | 98.3 | 0 | 0 | 26 | 0 |
| snapshot:2025-01-20 | 2025-01-20 | arm64 | 1514 | 1484 | 98.0 | 0 | 0 | 30 | 0 |
| snapshot:2025-04-30 | 2025-04-30 | amd64 | 1594 | 1565 | 98.2 | 0 | 0 | 29 | 0 |
| snapshot:2025-04-30 | 2025-04-30 | arm64 | 1594 | 1546 | 97.0 | 13 | 2 | 33 | 0 |
| snapshot:2025-05-23 | 2025-05-23 | amd64 | 1631 | 1599 | 98.0 | 0 | 0 | 32 | 1 |
| snapshot:2025-05-23 | 2025-05-23 | arm64 | 1631 | 1595 | 97.8 | 0 | 0 | 36 | 1 |
| snapshot:2025-08-20 | 2025-08-20 | amd64 | 1704 | 1678 | 98.5 | 0 | 0 | 26 | 2 |
| snapshot:2025-08-20 | 2025-08-20 | arm64 | 1704 | 1674 | 98.2 | 0 | 0 | 30 | 2 |
| snapshot:2025-11-19 | 2025-11-19 | amd64 | 1778 | 1753 | 98.6 | 0 | 0 | 25 | 2 |
| snapshot:2025-11-19 | 2025-11-19 | arm64 | 1778 | 1742 | 98.0 | 7 | 0 | 29 | 2 |
| snapshot:2026-01-28 | 2026-01-28 | amd64 | 1847 | 1821 | 98.6 | 0 | 0 | 26 | 0 |
| snapshot:2026-01-28 | 2026-01-28 | arm64 | 1847 | 1808 | 97.9 | 8 | 0 | 31 | 0 |
| snapshot:2026-04-13 | 2026-04-13 | amd64 | 2003 | 1970 | 98.3 | 0 | 0 | 33 | 0 |
| snapshot:2026-04-13 | 2026-04-13 | arm64 | 2003 | 1966 | 98.2 | 0 | 0 | 37 | 0 |
| snapshot:2026-06-18 | 2026-06-18 | amd64 | 2152 | 2067 | 96.0 | 0 | 0 | 85 | 0 |
| snapshot:2026-06-18 | 2026-06-18 | arm64 | 2152 | 2062 | 95.8 | 0 | 0 | 90 | 0 |
| snapshot:2026-09-11 | 2026-09-11 | amd64 | 2281 | 2244 | 98.4 | 0 | 0 | 37 | 2 |
| snapshot:2026-09-11 | 2026-09-11 | arm64 | 2281 | 2241 | 98.2 | 0 | 0 | 40 | 2 |
| snapshot:2026-10-05 | 2026-10-05 | amd64 | 2469 | 2434 | 98.6 | 0 | 0 | 35 | 2 |
| snapshot:2026-10-05 | 2026-10-05 | arm64 | 2469 | 2431 | 98.5 | 0 | 0 | 38 | 2 |
| snapshot:2026-11-16 | 2026-11-16 | amd64 | 2485 | 2464 | 99.2 | 0 | 0 | 21 | 13 |
| snapshot:2026-11-16 | 2026-11-16 | arm64 | 2485 | 2461 | 99.0 | 0 | 0 | 24 | 13 |
| main | 2026-11-16 | amd64 | 2485 | 2464 | 99.2 | 0 | 0 | 21 | 13 |
| main | 2026-11-16 | arm64 | 2485 | 2461 | 99.0 | 0 | 0 | 24 | 13 |
| main | HEAD | amd64 | 2547 | 1986 | 78.0 | 478 | 0 | 83 | 13 |
| main | HEAD | arm64 | 2547 | 1983 | 77.9 | 478 | 0 | 86 | 13 |
| testing | HEAD | amd64 | 2547 | 2526 | 99.2 | 0 | 0 | 21 | 2 |
| testing | HEAD | arm64 | 2547 | 2523 | 99.1 | 0 | 0 | 24 | 2 |

Extra: packages of the source that rosdistro does not list at this reference. Rows with differences: `mismatches.csv`.

## Rebuilds without a change of the rosdistro version

| From snapshot | To snapshot | Arch | Same rosdistro version | Package rebuilt | % |
|---|---|---|---|---|---|
| 2024-05-23 | 2024-06-18 | amd64 | 971 | 187 | 19.3 |
| 2024-05-23 | 2024-06-18 | arm64 | 968 | 184 | 19.0 |
| 2024-06-18 | 2024-07-05 | amd64 | 836 | 835 | 99.9 |
| 2024-06-18 | 2024-07-05 | arm64 | 833 | 832 | 99.9 |
| 2024-07-05 | 2024-07-23 | amd64 | 1089 | 570 | 52.3 |
| 2024-07-05 | 2024-07-23 | arm64 | 1086 | 567 | 52.2 |
| 2024-07-23 | 2024-08-26 | amd64 | 1062 | 254 | 23.9 |
| 2024-07-23 | 2024-08-26 | arm64 | 1062 | 254 | 23.9 |
| 2024-08-26 | 2024-09-19 | amd64 | 1008 | 723 | 71.7 |
| 2024-08-26 | 2024-09-19 | arm64 | 1008 | 723 | 71.7 |
| 2024-09-19 | 2024-10-18 | amd64 | 1116 | 94 | 8.4 |
| 2024-09-19 | 2024-10-18 | arm64 | 1115 | 94 | 8.4 |
| 2024-10-18 | 2024-11-21 | amd64 | 1164 | 611 | 52.5 |
| 2024-10-18 | 2024-11-21 | arm64 | 1160 | 607 | 52.3 |
| 2024-11-21 | 2024-12-23 | amd64 | 937 | 936 | 99.9 |
| 2024-11-21 | 2024-12-23 | arm64 | 937 | 936 | 99.9 |
| 2024-12-23 | 2025-01-20 | amd64 | 1312 | 321 | 24.5 |
| 2024-12-23 | 2025-01-20 | arm64 | 1308 | 317 | 24.2 |
| 2025-01-20 | 2025-04-30 | amd64 | 835 | 835 | 100.0 |
| 2025-01-20 | 2025-04-30 | arm64 | 835 | 835 | 100.0 |
| 2025-04-30 | 2025-05-23 | amd64 | 1316 | 378 | 28.7 |
| 2025-04-30 | 2025-05-23 | arm64 | 1305 | 728 | 55.8 |
| 2025-05-23 | 2025-08-20 | amd64 | 895 | 672 | 75.1 |
| 2025-05-23 | 2025-08-20 | arm64 | 895 | 672 | 75.1 |
| 2025-08-20 | 2025-11-19 | amd64 | 1092 | 812 | 74.4 |
| 2025-08-20 | 2025-11-19 | arm64 | 1092 | 812 | 74.4 |
| 2025-11-19 | 2026-01-28 | amd64 | 1236 | 1236 | 100.0 |
| 2025-11-19 | 2026-01-28 | arm64 | 1244 | 1244 | 100.0 |
| 2026-01-28 | 2026-04-13 | amd64 | 1280 | 1279 | 99.9 |
| 2026-01-28 | 2026-04-13 | arm64 | 1273 | 1272 | 99.9 |
| 2026-04-13 | 2026-06-18 | amd64 | 1362 | 1117 | 82.0 |
| 2026-04-13 | 2026-06-18 | arm64 | 1362 | 1117 | 82.0 |
| 2026-06-18 | 2026-09-11 | amd64 | 1368 | 1053 | 77.0 |
| 2026-06-18 | 2026-09-11 | arm64 | 1367 | 1052 | 77.0 |
| 2026-09-11 | 2026-10-05 | amd64 | 1934 | 1586 | 82.0 |
| 2026-09-11 | 2026-10-05 | arm64 | 1931 | 1586 | 82.1 |
| 2026-10-05 | 2026-11-16 | amd64 | 1709 | 1486 | 87.0 |
| 2026-10-05 | 2026-11-16 | arm64 | 1706 | 1606 | 94.1 |

Packages without a release tag: `release_tags_missing.csv`.
