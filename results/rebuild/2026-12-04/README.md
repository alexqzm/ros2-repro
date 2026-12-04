# Stage 3: rebuild of ROS build farm packages (sample jazzy-2026-11-16-n250)

Computed with `python -m rosrepro.rebuilds` (rosrepro 0.2.0). Runs (`data/jazzy-rebuild/`): jazzy-2026-11-16-n250-run47210563918, jazzy-2026-11-16-n250-rerun-run47253213734; the result of a package comes from the first run in which it was built.

## Summary

- Packages: 250; bit for bit: 193, package only: 0, differs: 57, not built: 0.
- Share reproducible bit for bit: 77.2%, 95% Wilson interval 71.6% to 82.0%; among the built packages (250): 77.2%.
- Stratified estimate of the share of matching packages (stratum weights N_h/N): 77.2%, 95% interval 73.5% to 80.9% (normal approximation with the finite population correction).
- With the environment corrected (confirming rebuilds below): 206 of 250, 82.4%, Wilson interval 77.2% to 86.6%.
- Our two builds: deterministic: 214, hashseed: 35, nondeterministic: 1.
- ROS environment restored exactly (no ROS package built later than the official one): 231 of 250.
- Sources: building: 202, gbp: 48.

## By stratum

| Stratum | Packages | Bit for bit | Package only | Differs | Not built |
|---|---|---|---|---|---|
| compiled | 114 | 106 | 0 | 8 | 0 |
| interfaces | 39 | 6 | 0 | 33 | 0 |
| other | 74 | 62 | 0 | 12 | 0 |
| python | 15 | 15 | 0 | 0 | 0 |
| vendor | 8 | 4 | 0 | 4 | 0 |

Shares of matching packages by stratum (N_h: size of the stratum in the population):

| Stratum | N_h | n_h | Matched | Share | Wilson interval |
|---|---|---|---|---|---|
| compiled | 1123 | 114 | 106 | 93.0% | 86.8% to 96.4% |
| interfaces | 386 | 39 | 6 | 15.4% | 7.2% to 29.7% |
| other | 729 | 74 | 62 | 83.8% | 73.8% to 90.5% |
| python | 149 | 15 | 15 | 100.0% | 79.6% to 100.0% |
| vendor | 77 | 8 | 4 | 50.0% | 21.5% to 78.5% |

## Hidden inputs: classes of mismatches

The labels are in `causes.json` next to this README; packages that matched after the environment was corrected are counted in their class.

| Class | Packages | Package names | Evidence |
|---|---|---|---|
| H1-rosidl: rosidl code generator: set iteration order depends on PYTHONHASHSEED | 34 | automotive-navigation-msgs, autoware-adapi-v1-msgs, autoware-internal-planning-msgs, autoware-perception-msgs, cob-msgs, data-tamer-msgs, data-tamer-tools, ds-dbw-msgs, dynamic-tf-publisher, etsi-its-spatem-ts-msgs, fusioncore-ros, grid-map-msgs, kartech-linear-actuator-msgs, leo-msgs, map-msgs, marker-msgs, marti-introspection-msgs, moveit-task-constructor-msgs, mqtt-client-interfaces, nebula-msgs, nmea-msgs, novatel-oem6-msgs, orbbec-camera-msgs, rmf-door-msgs, rmw-dds-common, robot-localization, rosbag2-interfaces, rosbag2-performance-benchmarking-msgs, septentrio-gnss-driver, soccer-model-msgs, statistics-msgs, theora-image-transport, tobas-mission-msgs, twist-mux-msgs | our two builds differ, the two with PYTHONHASHSEED=0 match; the generated *__description.c files and the rosidl_generator_c libraries differ |
| H1-rosidl, probable: the same mechanism, not confirmed | 1 | open-sound-control-msgs | our two builds match each other; only the rosidl_generator_c library differs from the official one (Build ID and debuglink) |
| H1-pip: random name of the pip temporary directory in .pyc files | 1 | mvsim | our four builds, including the two with PYTHONHASHSEED=0, differ; the .pyc files record different pip-target-… directories |
| H2: dependency drift: timestamps of the environment hook files from ament_cmake_core | 13 | ament-download, asio-cmake-module, canboat-vendor, ecl-build, etsi-its-denm-coding, fastrtps-cmake-module, gz-ogre-next-vendor, lanelet2-python, nlohmann-json-schema-validator-vendor, ros-environment, ros-workspace, tinyxml2-vendor, urg-c | only the timestamps of ament_prefix_path.sh and path.sh differ; a rebuild against a snapshot in which all ROS dependencies were built before the official build (2026-04-13, 2026-06-18, 2026-09-11) matched bit for bit |
| H2, no snapshot: the same drift, no way to check it: no suitable snapshot | 5 | tobas-dparam-common, tobas-quadprog, tobas-real-common, tobas-string-tools, tobas-wind-model | the same two files differ (2026-02-23 15:57:35 in the official package); the packages were built on 2026-10-19, the nearest snapshot is 2026-11-16, and in it 16 dependencies were built later |
| H3: build machine: -mtune=native | 1 | mrpt-libposes | the machine code of libmrpt-bayes and libmrpt-poses differs; MRPT compiles with -mtune=native (stage 2) |
| H4: the build farm's wall-clock time in file modification dates | 2 | audio-common, gtsam | gtsam: Pose2.h is modified by the patch debian-changes-4.2.0-4noble during unpacking; the official file has 05:53:19, one second before the build timestamp, so its date is not clamped (ours has 05:53:20); audio_common: the date in the changelog of the source package (2026-09-24 07:00) is later than the farm's build of it (2026-09-21 00:35:50), and the date of debian/copyright from that build reached the package; we rebuilt the source package from the tag |

## Packages

| Package | Stratum | Result | Two builds | ROS later | Sources | Run | Differing files |
|---|---|---|---|---|---|---|---|
| ros-jazzy-ament-black | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ament-cmake-cpplint | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ament-pclint | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-apex-test-tools | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-apriltag-ros | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-behavior-velocity-planner-common | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-common-msgs | interfaces | bit for bit | hashseed | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-core | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-core-localization | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-ekf-localizer | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-euclidean-cluster-object-detector | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-geography-utils | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-motion-velocity-planner-common | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-perception-objects-converter | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-sample-vehicle-description | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-twist2accel | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-autoware-utils-geometry | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-behaviortree-cpp | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-bondpy | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-camera-calibration | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-canopen-402-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-canopen-inventus-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-cie-sample-application | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-class-loader | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-clearpath-config | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-coal | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-color-util | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-compass-conversions | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-crane-plus-control | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-cras-cpp-common | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-cras-lint | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-crazyflie-server-py | other | bit for bit | deterministic | 0 | building | 47253213734 | — |
| ros-jazzy-cx-config-plugin | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-cx-tf2-pose-tracker-plugin | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-demo-nodes-cpp-native | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-depthai-bridge | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-depthai-bridge-v3 | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-dispatcher | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ds-dbw-can | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-easynav-nav2-bridge | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-easynav-sensors | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-ecl-mpl | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-eigenpy | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-etsi-its-messages | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-event-camera-tools | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-examples-rclcpp-minimal-action-server | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-examples-rclcpp-minimal-publisher | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-examples-rclcpp-minimal-timer | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-examples-rclpy-executors | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-examples-rclpy-minimal-action-client | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-examples-tf2-py | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-fadecandy-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-filters | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-fuse-loss | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-fuse-models | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-generate-parameter-library-py | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-geometric-shapes | interfaces | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-gmock-vendor | vendor | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-grbl-ros | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-grid-map | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-grid-map-sdf | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-grid-map-visualization | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-gz-common-vendor | vendor | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-gz-rendering-vendor | vendor | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-gz-transport-vendor | vendor | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-hardware-interface-testing | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-husarion-components-description | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-iceoryx-introspection | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-image-transport-plugins | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-image-view | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-intra-process-demo | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-irobot-create-control | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-irobot-create-gz-sim | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-irobot-create-gz-toolbox | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-joint-command-topic-hardware-interface | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-jsk-data | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-kairos | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-kdl-parser | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-kinematics-interface-kdl | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-kuka-external-control-sdk | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-kuka-kr-moveit-config | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-kuka-rsi-simulator | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-laser-proc | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-launch | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-launch-testing-ros | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-leo-fw | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-leo-gz-plugins | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-libg2o | compiled | bit for bit | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-localization-msgs-tools | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-log-view | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-magnetometer-pipeline | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-microstrain-inertial-driver | interfaces | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-microstrain-inertial-rqt | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mocap-optitrack | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-mola-common | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mola-demos | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mola-relocalization | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-moveit | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-moveit-resources-fanuc-moveit-config | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-moveit-resources-prbt-moveit-config | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-moveit-ros-perception | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-mp2p-icp | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mrpt-bayes | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mrpt-comms | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mrpt-math | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mrpt-msgs-bridge | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mrpt-sensor-gnss-nmea | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-mrpt-serialization | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-nav2-behavior-tree | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-nav2-lifecycle-manager | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-nav2-route | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-nav2-util | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-nav2-velocity-smoother | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-nebula-velodyne-common | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-ntrip-client | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-open-manipulator-moveit-config | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-opennav-docking-bt | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-pendulum-control | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-phidgets-digital-inputs | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-pick-ik | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-point-cloud-transport-py | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-pointcloud-conversions | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-pointcloud-to-laserscan | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-py-trees | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-py-trees-ros-tutorials | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-py-trees-ros-viewer | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-raspimouse-navigation | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rcl-logging-spdlog | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rdl-urdfreader | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-realsense2-description | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-realtime-tools | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-rmf-task | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-rmf-visualization-msgs | interfaces | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rmf-visualization-rviz2-plugins | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rmw-implementation-cmake | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-robstride-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ros-babel-fish | interfaces | bit for bit | deterministic | 0 | gbp | 47253213734 | — |
| ros-jazzy-ros2-control-test-assets | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ros2-medkit-action-status-bridge | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-ros2-medkit-param-beacon | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-ros2ai | python | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-ros2lifecycle | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rosbag2-compression | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rosbag2-to-video | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rosbot-hardware-interfaces | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rosbridge-suite | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rplidar-ros | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rqt-image-overlay | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rqt-image-view | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rqt-multiplot | interfaces | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rqt-robot-dashboard | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rqt-tf-tree | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rtest | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-rviz-2d-overlay-plugins | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-sick-safevisionary-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-smach | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-so-arm-100-hardware | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-sophus | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-spacenav | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-spinnaker-camera-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-swri-geometry-util | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-system-webview | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-tf2-eigen-kdl | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-tile-map | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas-core | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas-dummy-pkg | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas-dynamixel | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas-kdl-conversions | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas-ssh-client | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-tobas-tile-proxy | python | bit for bit | deterministic | 0 | gbp | 47253213734 | — |
| ros-jazzy-topic-monitor | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-topic-tools | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-tracetools-analysis | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-tracetools-trace | other | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-turtlebot3-autorace-detect | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot3-description | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot3-manipulation-description | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot3-manipulation-hardware | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot3-manipulation-moveit-config | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot3-manipulation-navigation2 | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot3-simulations | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-turtlebot4-bringup | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ur-simulation-gz | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ur10-inverse-dynamics-solver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-urdf | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-vision-msgs-rviz-plugins | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-webots-ros2-driver | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-webots-ros2-epuck | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-wirestead | compiled | bit for bit | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-xacro | python | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-zed-description | other | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-zenoh-security-tools | compiled | bit for bit | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-ament-download | other | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-asio-cmake-module | other | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-audio-common | other | differs | deterministic | 0 | gbp | 47210563918 | — |
| ros-jazzy-automotive-navigation-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/automotive_navigation_msgs/automotive_navigation_msgs/msg/detail/point_of_interest_response__description.c`, `./opt/ros/jazzy/include/automotive_navigation_msgs/automotive_navigation_msgs/msg/detail/road_network_boundaries__description.c` … |
| ros-jazzy-autoware-adapi-v1-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/autoware_adapi_v1_msgs/autoware_adapi_v1_msgs/msg/detail/diag_graph_status__description.c`, `./opt/ros/jazzy/include/autoware_adapi_v1_msgs/autoware_adapi_v1_msgs/msg/detail/diag_graph_struct__description.c` … |
| ros-jazzy-autoware-internal-planning-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/autoware_internal_planning_msgs/autoware_internal_planning_msgs/msg/detail/candidate_trajectories__description.c`, `./opt/ros/jazzy/include/autoware_internal_planning_msgs/autoware_internal_planning_msgs/msg/detail/candidate_trajectory__description.c` … |
| ros-jazzy-autoware-perception-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/autoware_perception_msgs/autoware_perception_msgs/msg/detail/detected_object__description.c`, `./opt/ros/jazzy/include/autoware_perception_msgs/autoware_perception_msgs/msg/detail/detected_object_kinematics__description.c` … |
| ros-jazzy-canboat-vendor | vendor | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-cob-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/cob_msgs/cob_msgs/msg/detail/dashboard_state__description.c`, `./opt/ros/jazzy/include/cob_msgs/cob_msgs/msg/detail/site_survey__description.c` … |
| ros-jazzy-data-tamer-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libdata_tamer_msgs__rosidl_generator_c.so` |
| ros-jazzy-data-tamer-tools | compiled | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libdata_tamer_tools__rosidl_generator_c.so` |
| ros-jazzy-ds-dbw-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/ds_dbw_msgs/ds_dbw_msgs/msg/detail/brake_air__description.c`, `./opt/ros/jazzy/include/ds_dbw_msgs/ds_dbw_msgs/msg/detail/brake_info__description.c` … |
| ros-jazzy-dynamic-tf-publisher | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/dynamic_tf_publisher/dynamic_tf_publisher/srv/detail/set_dynamic_tf__description.c`, `./opt/ros/jazzy/lib/libdynamic_tf_publisher__rosidl_generator_c.so` |
| ros-jazzy-ecl-build | other | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-etsi-its-denm-coding | compiled | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-etsi-its-spatem-ts-msgs | interfaces | differs | hashseed | 0 | building | 47253213734 | `./opt/ros/jazzy/include/etsi_its_spatem_ts_msgs/etsi_its_spatem_ts_msgs/msg/detail/advisory_speed__description.c`, `./opt/ros/jazzy/include/etsi_its_spatem_ts_msgs/etsi_its_spatem_ts_msgs/msg/detail/advisory_speed_list__description.c` … |
| ros-jazzy-fastrtps-cmake-module | other | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-fusioncore-ros | interfaces | differs | hashseed | 0 | gbp | 47210563918 | `./opt/ros/jazzy/include/fusioncore_ros/fusioncore_ros/msg/detail/filter_health__description.c`, `./opt/ros/jazzy/include/fusioncore_ros/fusioncore_ros/msg/detail/gnss_status__description.c` … |
| ros-jazzy-grid-map-msgs | compiled | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/grid_map_msgs/grid_map_msgs/msg/detail/grid_map__description.c`, `./opt/ros/jazzy/include/grid_map_msgs/grid_map_msgs/msg/detail/grid_map_info__description.c` … |
| ros-jazzy-gtsam | compiled | differs | deterministic | 0 | building | 47210563918 | — |
| ros-jazzy-gz-ogre-next-vendor | vendor | differs | deterministic | 17 | building | 47210563918 | — |
| ros-jazzy-kartech-linear-actuator-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/kartech_linear_actuator_msgs/kartech_linear_actuator_msgs/msg/detail/actuator_unique_id_req__description.c`, `./opt/ros/jazzy/include/kartech_linear_actuator_msgs/kartech_linear_actuator_msgs/msg/detail/auto_zero_cal_cmd__description.c` … |
| ros-jazzy-lanelet2-python | compiled | differs | deterministic | 1 | building | 47210563918 | — |
| ros-jazzy-leo-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libleo_msgs__rosidl_generator_c.so` |
| ros-jazzy-map-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/map_msgs/map_msgs/msg/detail/occupancy_grid_update__description.c`, `./opt/ros/jazzy/include/map_msgs/map_msgs/msg/detail/point_cloud2_update__description.c` … |
| ros-jazzy-marker-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/marker_msgs/marker_msgs/msg/detail/fiducial_detection__description.c`, `./opt/ros/jazzy/include/marker_msgs/marker_msgs/msg/detail/marker__description.c` … |
| ros-jazzy-marti-introspection-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/marti_introspection_msgs/marti_introspection_msgs/msg/detail/node_info__description.c`, `./opt/ros/jazzy/lib/libmarti_introspection_msgs__rosidl_generator_c.so` |
| ros-jazzy-moveit-task-constructor-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/moveit_task_constructor_msgs/moveit_task_constructor_msgs/action/detail/execute_task_solution__description.c`, `./opt/ros/jazzy/include/moveit_task_constructor_msgs/moveit_task_constructor_msgs/msg/detail/solution__description.c` … |
| ros-jazzy-mqtt-client-interfaces | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libmqtt_client_interfaces__rosidl_generator_c.so` |
| ros-jazzy-mrpt-libposes | other | differs | deterministic | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libmrpt-bayes.so.2.15.21`, `./opt/ros/jazzy/lib/libmrpt-poses.so.2.15.21` |
| ros-jazzy-mvsim | compiled | differs | nondeterministic | 0 | gbp | 47210563918 | `./opt/ros/jazzy/lib/python3/dist-packages/mvsim_comms/__pycache__/__init__.cpython-312.pyc`, `./opt/ros/jazzy/lib/python3/dist-packages/mvsim_msgs/__pycache__/AdvertiseServiceRequest_pb2.cpython-312.pyc` … |
| ros-jazzy-nebula-msgs | interfaces | differs | hashseed | 0 | gbp | 47210563918 | `./opt/ros/jazzy/include/nebula_msgs/nebula_msgs/msg/detail/nebula_packets__description.c` |
| ros-jazzy-nlohmann-json-schema-validator-vendor | vendor | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-nmea-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/nmea_msgs/nmea_msgs/msg/detail/gpgga__description.c`, `./opt/ros/jazzy/include/nmea_msgs/nmea_msgs/msg/detail/gpgsa__description.c` … |
| ros-jazzy-novatel-oem6-msgs | interfaces | differs | hashseed | 0 | gbp | 47210563918 | `./opt/ros/jazzy/lib/libnovatel_oem6_msgs__rosidl_generator_c.so` |
| ros-jazzy-open-sound-control-msgs | interfaces | differs | deterministic | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libopen_sound_control_msgs__rosidl_generator_c.so` |
| ros-jazzy-orbbec-camera-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/orbbec_camera_msgs/orbbec_camera_msgs/msg/detail/depth_filters_status__description.c`, `./opt/ros/jazzy/include/orbbec_camera_msgs/orbbec_camera_msgs/msg/detail/device_info__description.c` … |
| ros-jazzy-rmf-door-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/rmf_door_msgs/rmf_door_msgs/msg/detail/door_request__description.c`, `./opt/ros/jazzy/include/rmf_door_msgs/rmf_door_msgs/msg/detail/door_sessions__description.c` … |
| ros-jazzy-rmw-dds-common | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/librmw_dds_common__rosidl_generator_c.so` |
| ros-jazzy-robot-localization | interfaces | differs | hashseed | 0 | building | 47253213734 | `./opt/ros/jazzy/include/robot_localization/robot_localization/srv/detail/from_ll__description.c`, `./opt/ros/jazzy/include/robot_localization/robot_localization/srv/detail/from_ll_array__description.c` … |
| ros-jazzy-ros-environment | other | differs | deterministic | 1 | building | 47210563918 | — |
| ros-jazzy-ros-workspace | other | differs | deterministic | 1 | building | 47210563918 | — |
| ros-jazzy-rosbag2-interfaces | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/rosbag2_interfaces/rosbag2_interfaces/srv/detail/play__description.c`, `./opt/ros/jazzy/lib/librosbag2_interfaces__rosidl_generator_c.so` |
| ros-jazzy-rosbag2-performance-benchmarking-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/librosbag2_performance_benchmarking_msgs__rosidl_generator_c.so` |
| ros-jazzy-septentrio-gnss-driver | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/septentrio_gnss_driver/septentrio_gnss_driver/msg/detail/base_vector_cart__description.c`, `./opt/ros/jazzy/include/septentrio_gnss_driver/septentrio_gnss_driver/msg/detail/meas_epoch__description.c` … |
| ros-jazzy-soccer-model-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/soccer_model_msgs/soccer_model_msgs/msg/detail/ball__description.c`, `./opt/ros/jazzy/include/soccer_model_msgs/soccer_model_msgs/msg/detail/obstacle__description.c` … |
| ros-jazzy-statistics-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libstatistics_msgs__rosidl_generator_c.so` |
| ros-jazzy-theora-image-transport | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/include/theora_image_transport/theora_image_transport/msg/detail/packet__description.c` |
| ros-jazzy-tinyxml2-vendor | vendor | differs | deterministic | 16 | building | 47210563918 | — |
| ros-jazzy-tobas-dparam-common | other | differs | deterministic | 16 | gbp | 47210563918 | — |
| ros-jazzy-tobas-mission-msgs | interfaces | differs | hashseed | 0 | gbp | 47210563918 | `./opt/ros/jazzy/include/tobas_mission_msgs/tobas_mission_msgs/action/detail/execute_mission__description.c`, `./opt/ros/jazzy/lib/libtobas_mission_msgs__rosidl_generator_c.so` |
| ros-jazzy-tobas-quadprog | other | differs | deterministic | 16 | gbp | 47210563918 | — |
| ros-jazzy-tobas-real-common | other | differs | deterministic | 16 | gbp | 47210563918 | — |
| ros-jazzy-tobas-string-tools | compiled | differs | deterministic | 16 | gbp | 47210563918 | — |
| ros-jazzy-tobas-wind-model | other | differs | deterministic | 16 | gbp | 47210563918 | — |
| ros-jazzy-twist-mux-msgs | interfaces | differs | hashseed | 0 | building | 47210563918 | `./opt/ros/jazzy/lib/libtwist_mux_msgs__rosidl_generator_c.so` |
| ros-jazzy-urg-c | compiled | differs | deterministic | 16 | building | 47210563918 | — |

## Check of dependency drift

| Package | ROS snapshot for the environment | ROS later | Result | Two builds |
|---|---|---|---|---|
| ros-jazzy-ament-download | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-asio-cmake-module | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-canboat-vendor | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-ecl-build | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-etsi-its-denm-coding | 2026-09-11 | 0 | bit for bit | deterministic |
| ros-jazzy-fastrtps-cmake-module | 2026-06-18 | 0 | bit for bit | deterministic |
| ros-jazzy-gz-ogre-next-vendor | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-lanelet2-python | 2026-09-11 | 0 | bit for bit | deterministic |
| ros-jazzy-nlohmann-json-schema-validator-vendor | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-ros-environment | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-ros-workspace | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-tinyxml2-vendor | 2026-04-13 | 0 | bit for bit | deterministic |
| ros-jazzy-urg-c | 2026-04-13 | 0 | bit for bit | deterministic |
