/* Stage 4, case T1 (see README.md): a simulated compromise of the build farm. The compilers of the
 * "farm" build get "-include" of this header, so every C and C++ object file of the package carries
 * the string below. It has no effect at run time; it only marks code that the published sources do
 * not contain. */
__attribute__((used)) static const char ros2_repro_stage4_marker[] =
    "ros2-repro stage 4: code injected by a simulated build farm compromise";
