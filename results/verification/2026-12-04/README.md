# What a verifier can check, and at what cost (sample jazzy-2026-11-16-n250)

Computed with `python -m rosrepro.verification` (rosrepro 0.2.0) from the stage 3 runs (`data/jazzy-rebuild/`): jazzy-2026-11-16-n250-run47210563918, jazzy-2026-11-16-n250-rerun-run47253213734. Definitions are in the module's docstring.

## Levels of verification

Sample of 250 packages; population 2464 packages. A higher level accepts everything that a lower one accepts.

| Level | Packages | Share | Wilson interval | Stratified estimate | Unverifiable in the population |
|---|---|---|---|---|---|
| Bit for bit | 193 of 250 | 77.2% | 71.6% to 82.0% | 77.2% (73.5% to 80.9%) | about 562 (470 to 654) |
| Bit for bit, environment corrected | 206 of 250 | 82.4% | 77.2% to 86.6% | 82.3% (79.4% to 85.3%) | about 435 (363 to 507) |
| Same content | 213 of 250 | 85.2% | 80.3% to 89.1% | 85.1% (82.9% to 87.4%) | about 366 (310 to 422) |

By stratum (packages that pass each level):

| Stratum | n | Bit for bit | Environment corrected | Same content |
|---|---|---|---|---|
| compiled | 114 | 106 | 109 | 111 |
| interfaces | 39 | 6 | 6 | 6 |
| other | 74 | 62 | 68 | 73 |
| python | 15 | 15 | 15 | 15 |
| vendor | 8 | 4 | 8 | 8 |

Packages that differ only in modification times: H2: 13, H2, no snapshot: 5, H4: 2.

## What stays unverifiable

- Packages whose content differs: 37; by class: H1-pip: 1, H1-rosidl: 34, H1-rosidl, probable: 1, H3: 1; by stratum: compiled: 3, interfaces: 33, other: 1.
- Differing files per package: median 3, from 1 to 53; by kind: elf: 35, generated_source: 197, python: 53. Every other file of these packages matches, except that the diffoscope report of ros-jazzy-mrpt-libposes was cut at its 2 MB limit and may hide further differing files.

## Cost

- Time to verify one package: median 128 s (quartiles 93 and 198 s), mean 192.8 s (bootstrap 95% interval 166.4 to 223.5 s), at most 2127 s. Median by stratum: compiled 164 s, interfaces 141 s, other 94 s, python 83 s, vendor 202 s.
- Median components: sources 15 s, environment download 39 s, one build 20.5 s, installation and the rest 30 s.
- Download per package with an empty cache: median 194 MB, mean 249 MB; 62.3 GB for the whole sample, but only 1.87 GB in 2570 distinct files with a shared cache.

New builds between consecutive snapshots (amd64):

| From | To | Packages | New builds |
|---|---|---|---|
| 2024-05-23 | 2024-06-18 | 1125 | 341 |
| 2024-06-18 | 2024-07-05 | 1192 | 1191 |
| 2024-07-05 | 2024-07-23 | 1233 | 714 |
| 2024-07-23 | 2024-08-26 | 1301 | 493 |
| 2024-08-26 | 2024-09-19 | 1327 | 1042 |
| 2024-09-19 | 2024-10-18 | 1370 | 348 |
| 2024-10-18 | 2024-11-21 | 1395 | 842 |
| 2024-11-21 | 2024-12-23 | 1456 | 1455 |
| 2024-12-23 | 2025-01-20 | 1488 | 497 |
| 2025-01-20 | 2025-04-30 | 1565 | 1565 |
| 2025-04-30 | 2025-05-23 | 1600 | 662 |
| 2025-05-23 | 2025-08-20 | 1680 | 1457 |
| 2025-08-20 | 2025-11-19 | 1755 | 1475 |
| 2025-11-19 | 2026-01-28 | 1821 | 1821 |
| 2026-01-28 | 2026-04-13 | 1970 | 1969 |
| 2026-04-13 | 2026-06-18 | 2067 | 1822 |
| 2026-06-18 | 2026-09-11 | 2246 | 1931 |
| 2026-09-11 | 2026-10-05 | 2436 | 2088 |
| 2026-10-05 | 2026-11-16 | 2477 | 2254 |

Projected machine time (mean time per package; 20 jobs in parallel for the wall time):

| What | Builds | Machine hours | 95% interval | Wall hours |
|---|---|---|---|---|
| last interval | 2254 | 121 | 104 to 140 | 6.0 |
| median interval | 1455 | 78 | 67 to 90 | 3.9 |
| whole population | 2464 | 132 | 114 to 153 | 6.6 |

Per package: `packages.csv`.
