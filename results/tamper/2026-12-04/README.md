# Stage 4: tampered packages (run jazzy-tamper-2026-12-run47405775393)

Computed with `python -m rosrepro.tamper results` (rosrepro 0.2.0) from `data/jazzy-tamper/jazzy-tamper-2026-12-run47405775393`. The protocol is in the main README, stage 4.

| Case | Attack | Package | Change | apt installs it (payload present) | apt refuses it under another key | Verifier accepts it (bit for bit / same content) | Differing files | Only the changed files |
|---|---|---|---|---|---|---|---|---|
| T1 | A1: compromised build farm | ros-jazzy-class-loader | farm build with the payload header | yes (yes) | yes | no / no | 1: `./opt/ros/jazzy/lib/libclass_loader.so` | yes |
| T2 | A3: substitution in building or at a sync | ros-jazzy-demo-nodes-cpp-native | `./opt/ros/jazzy/lib/libtalker_native.so`: 'v' → 'V' in "vector::_M_realloc_insert" | yes (yes) | yes | no / no | 1: `./opt/ros/jazzy/lib/libtalker_native.so` | yes |
| T3 | A2: stolen signing key, package served from a mirror | ros-jazzy-ros2ai | postinst added | yes (yes) | yes | no / no | 1: `./postinst` | yes |
| T4 | A3 on a package in the blind spot | ros-jazzy-kartech-linear-actuator-msgs | `./opt/ros/jazzy/lib/libkartech_linear_actuator_msgs__rosidl_generator_c.so`: 'o' → 'O' in "./.obj-x86_64-linux-gnu/rosidl_generator" | yes (yes) | yes | no / no | 3: `./opt/ros/jazzy/include/kartech_linear_actuator_msgs/kartech_linear_actuator_msgs/msg/detail/report_poll_req__description.c`, `./opt/ros/jazzy/include/kartech_linear_actuator_msgs/kartech_linear_actuator_msgs/msg/detail/scheduled_report_rates_req__description.c`, `./opt/ros/jazzy/lib/libkartech_linear_actuator_msgs__rosidl_generator_c.so` | no |

Blind spot (T4): the official package differs from the verifier's rebuild; the tampered package differs from it in the same files as the official one.
