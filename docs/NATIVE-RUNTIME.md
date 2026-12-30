# Prove a new feature works in the full C++ simulator

**Deliver two artifacts:** keep the small [preview sidecar](SIMULATION.md),
and separately demonstrate the *real robot implementation* in a minimal native
C++ project. A green schema check, a compiled header or an adapter that returns
the expected number does not establish that the original firmware algorithm
works. The native test compiles the selected package and its dependencies into
WebAssembly and executes that code against virtual devices. It never flashes
a robot or opens the USB port.

## Author: create the case

1. Finish the new helper or native module using the [robot tutorial](TUTORIAL.md).
   Build its candidate archive normally. Submit it privately, not to this
   public SDK. Increment the feature version if the robot source changes.
2. Copy the fictional [window example](../simulator/native-example/case.json)
   to the private contribution at
   `native-candidates/<feature-id>/<feature-version>/case.json`. Set
   `feature.id` and `feature.version` to your candidate. The maintainer
   will resolve these against the exact source ZIP digest, not a floating branch.
3. Put a full ordinary `void autonomous()` in `files["src/main.cpp"]`.
   Include the appropriate installed umbrella or isolated API header. Call your
   feature's actual C++ functions. Do not copy or reimplement them in the test.
   You can split code between `src/` and `include/` with normal quoted includes.
   A `config` object describes any simulated hardware the code accesses; match
   port, direction, offsets and units. Pure arithmetic helpers can use an empty
   configuration. Pass a supported `field_package` or `null` for the default.
4. For each result, write exactly one stdout line such as
   `AERO_PROOF inside 1`, emitted by measuring the result (e.g. a return
   value, estimated position after a controlled disturbance, or sensor mask).
   Use `std::printf` and flush stdout. Do **not** print the answer as a constant.
   Include at least a nominal case and a boundary, rejection or recovery case.
   Add meaningful scoring units, reasoning and limits to the feature guide.
5. In `observations`, declare each unique `label`, expected number and absolute
   `tolerance`. Booleans use 0 or 1 with tolerance 0. For motion, justify
   nonzero tolerances and compare independent quantities rather than checking
   only that time passed or the autonomous returned.
6. Validate with the standard-library-only command:
   `python3 scripts/native_case.py check path/to/case.json`. It **only** checks
   structure. A missing header, link error, wrong sensor or bad result can
   still fail the private native run.

## Maintainer: verify the exact unpublished candidate

Keep the candidate index, sources and case in the private review checkout.
Use the owner-pinned validation tools. Confirm dependencies and conflicts in
the original package record; never loosen them just to make a test pass.
Render the private request using
`python3 scripts/native_case.py request case.json --index feature-manifest-v3.json --out request.json`.
The rendered request pins the source archive. The private verifier authenticates
the closed selection and compiles and links the test and real package into the
sandboxed guest with the approved toolchain. Run it and compare its report with
`python3 scripts/native_case.py verify case.json report.json`. Missing labels,
duplicate readings, nonfinite values, truncated output, other runtime modes,
or observations outside tolerance fail. Don't accept contributor-supplied
reports in place of an actual clean CI run. A reviewer still checks that the
code really exercises the changed API and that a deliberately incorrect result
would fail.

## Scope and privacy

New hardware needs an actual modeled or explicitly injectable interface.
If it is not supported, report it and extend the simulator before claiming
coverage; never convert it to a successful zero-valued stub. A simulated pass
is not validation of sensor accuracy, real physics, or competition readiness.
Keep actual feature names, archives, private telemetry, credentials and test
reports out of public issues, docs, logs and SDK examples. The public SDK is
for authoring; it does not unlock the private Depot.

For configurable features, follow the [Robot Rig → generated C++ tutorial](RIG-CODEGEN.md). It includes a complete fictional C++ package, a saved override and a generated-program behavior case. Stateless features may omit the Rig descriptor.
