# Stage 2: rebuild of ROS build farm packages (sample jazzy-2026-11-16-n50)

Computed with `python -m rosrepro.rebuilds` (rosrepro 0.2.0). Runs (`data/jazzy-rebuild/`): jazzy-2026-11-16-n50-run47187593983, jazzy-2026-11-16-n50-gbp-run47197581716, jazzy-2026-11-16-n50-gbp2-run47201324031; the result of a package comes from the first run in which it was built.

## Summary

- Packages: 50; bit for bit: 40, package only: 0, differs: 10, not built: 0.
- Share reproducible bit for bit: 80.0%, 95% Wilson interval 67.0% to 88.8%; among the built packages (50): 80.0%.
- With the environment corrected (confirming rebuilds below): 43 of 50, 86.0%, Wilson interval 73.8% to 93.0%.
- Our two builds: deterministic: 43, hashseed: 7.
- ROS environment restored exactly (no ROS package built later than the official one): 47 of 50.
- Sources: building: 43, gbp: 7.

## By stratum

| Stratum | Packages | Bit for bit | Package only | Differs | Not built |
|---|---|---|---|---|---|
| compiled | 23 | 23 | 0 | 0 | 0 |
| interfaces | 8 | 2 | 0 | 6 | 0 |
| other | 15 | 12 | 0 | 3 | 0 |
| python | 3 | 3 | 0 | 0 | 0 |
| vendor | 1 | 0 | 0 | 1 | 0 |

## Packages

| Package | Stratum | Result | Two builds | ROS later | Sources | Run | Differing files |
|---|---|---|---|---|---|---|---|
| ros-jazzy-ament-pclint | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-canopen-402-driver | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-canopen-inventus-driver | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-cie-sample-application | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-compass-conversions | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-cx-config-plugin | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-cx-tf2-pose-tracker-plugin | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-ecl-mpl | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-etsi-its-messages | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-examples-rclcpp-minimal-timer | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-examples-rclpy-executors | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-grid-map-sdf | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-hardware-interface-testing | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-kuka-external-control-sdk | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-leo-fw | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-log-view | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-magnetometer-pipeline | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-microstrain-inertial-driver | interfaces | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 | — |
| ros-jazzy-mola-demos | other | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 | — |
| ros-jazzy-nav2-behavior-tree | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-nav2-lifecycle-manager | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-nav2-util | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-opennav-docking-bt | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-phidgets-digital-inputs | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-pointcloud-to-laserscan | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-ros2ai | python | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 → 47201324031 | — |
| ros-jazzy-rosbag2-compression | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-rosbag2-to-video | python | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-so-arm-100-hardware | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-system-webview | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-theora-image-transport | interfaces | bit for bit | hashseed | 0 | building | 47187593983 | — |
| ros-jazzy-tobas-dummy-pkg | compiled | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 | — |
| ros-jazzy-tobas-kdl-conversions | other | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 | — |
| ros-jazzy-tobas-ssh-client | other | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 | — |
| ros-jazzy-topic-monitor | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-tracetools-trace | other | bit for bit | deterministic | 0 | gbp | 47187593983 → 47197581716 → 47201324031 | — |
| ros-jazzy-ur-simulation-gz | other | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-urdf | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-vision-msgs-rviz-plugins | compiled | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-xacro | python | bit for bit | deterministic | 0 | building | 47187593983 | — |
| ros-jazzy-asio-cmake-module | other | differs | deterministic | 16 | building | 47187593983 | — |
| ros-jazzy-autoware-perception-msgs | interfaces | differs | hashseed | 0 | building | 47187593983 | `./opt/ros/jazzy/include/autoware_perception_msgs/autoware_perception_msgs/msg/detail/detected_object__description.c`, `./opt/ros/jazzy/include/autoware_perception_msgs/autoware_perception_msgs/msg/detail/detected_object_kinematics__description.c` … |
| ros-jazzy-ds-dbw-msgs | interfaces | differs | hashseed | 0 | building | 47187593983 | `./opt/ros/jazzy/include/ds_dbw_msgs/ds_dbw_msgs/msg/detail/brake_info__description.c`, `./opt/ros/jazzy/include/ds_dbw_msgs/ds_dbw_msgs/msg/detail/brake_report__description.c` … |
| ros-jazzy-ecl-build | other | differs | deterministic | 16 | building | 47187593983 | — |
| ros-jazzy-etsi-its-spatem-ts-msgs | interfaces | differs | hashseed | 0 | building | 47187593983 | `./opt/ros/jazzy/include/etsi_its_spatem_ts_msgs/etsi_its_spatem_ts_msgs/msg/detail/advisory_speed__description.c`, `./opt/ros/jazzy/include/etsi_its_spatem_ts_msgs/etsi_its_spatem_ts_msgs/msg/detail/advisory_speed_list__description.c` … |
| ros-jazzy-marker-msgs | interfaces | differs | hashseed | 0 | building | 47187593983 | `./opt/ros/jazzy/include/marker_msgs/marker_msgs/msg/detail/fiducial_detection__description.c`, `./opt/ros/jazzy/include/marker_msgs/marker_msgs/msg/detail/marker__description.c` … |
| ros-jazzy-mrpt-libposes | other | differs | deterministic | 0 | building | 47187593983 | `./opt/ros/jazzy/lib/libmrpt-bayes.so.2.15.21`, `./opt/ros/jazzy/lib/libmrpt-poses.so.2.15.21` |
| ros-jazzy-rmw-dds-common | interfaces | differs | hashseed | 0 | building | 47187593983 | `./opt/ros/jazzy/include/rmw_dds_common/rmw_dds_common/msg/detail/participant_entities_info__description.c`, `./opt/ros/jazzy/lib/librmw_dds_common__rosidl_generator_c.so` |
| ros-jazzy-robot-localization | interfaces | differs | hashseed | 0 | building | 47187593983 | `./opt/ros/jazzy/include/robot_localization/robot_localization/srv/detail/from_ll__description.c`, `./opt/ros/jazzy/include/robot_localization/robot_localization/srv/detail/from_ll_array__description.c` … |
| ros-jazzy-tinyxml2-vendor | vendor | differs | deterministic | 16 | building | 47187593983 | — |

## Check of dependency drift

| Package | ROS snapshot for the environment | ROS later | Result | Two builds |
|---|---|---|---|---|
| ros-jazzy-asio-cmake-module | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-ecl-build | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-tinyxml2-vendor | 2026-04-13 | 0 | bit for bit | deterministic |
