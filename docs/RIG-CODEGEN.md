# Make your feature configurable in Robot Rig

The SIM's Robot Rig editor and exported robot C++ are two views of one project. An optional, versioned **Rig contract** tells the generator which fields to show, what C++ objects to construct, and which setup methods to call. An ordinary user writes their autonomous in a separate file. They should not have to retype the feature's initialization.

The public SDK contains only fictional examples. The readable descriptor authoring workflow below does not unlock a protected depot or change its encryption. Keep real source, names, test reports and release records in private review.

## 1. Implement the actual C++ API first

Start with a [helper or compiled feature](TUTORIAL.md). This tutorial's [complete fictional package](../simulator/rig-example/feature/) includes a stateful threshold gate: construct a `Window` with a minimum reading, then call `setEnabled(bool)`. It starts disabled, reads no devices and moves no mechanism. The constructor and methods must actually exist in the package's exported C++ API; JSON cannot implement them.

Do not move or configure hardware from global constructors. Store validated settings there, use bounded setup methods after device construction, and leave movement to the user's routine. Document units, safe ranges and what a disabled setting means. A starter gain or sensor offset is not evidence of physical tuning.

## 2. Add the descriptor beside your isolated API header

| Kind | Source path relative to the package's `files/` |
| --- | --- |
| Helper | `include/pluslib_extensions/<id>/rig_codegen.hpp` |
| Native additive | `overlay/<id>/include/pluslib/addons/<id>/rig_codegen.hpp` |

Use the [exact example](../simulator/rig-example/feature/files/include/pluslib_extensions/number-window-demo/rig_codegen.hpp). Despite its suffix this is **data only**: the file is exactly a comment starting with `/*AERO_RIG_CODEGEN_V1` on its own line, UTF-8 JSON on the following lines, then a line containing only `*/`, terminated by LF. Use LF throughout and no BOM. No code, second comment, embedded comment terminator, filenames, shell commands or templates are accepted. A NUL byte, C++ line splice or trigraph is also forbidden. The complete member is limited to 16 KiB; a single compact JSON line is fine.

- `schema: 1`, `feature_id` and `version` bind the contract to this exact package. There is no independent download, new public manifest, or password in the file. Digest verification of the authenticated original package covers this member.
- `fields` is an ordered list of at most 32 entries. Each has a unique `key`, a short printable ASCII `label` (1–80 characters), a `kind` (`number` or `bool`) and a type-correct `default`. Numbers must be finite and within ±1,000,000,000. Put units in labels. A numeric field can represent a gain or offset; it is not a typed sensor/device reference. Free-text C++ expressions and arbitrary device bindings are not supported by v1.
- `objects` gives up to 32 named C++ objects. Each entry is `{name,type,args}`. The type must be qualified within `pluslib_extensions::<id_snake>` or `lemlib::addons::<id_snake>`; the SDK-generated `feature_<id_snake>` spelling is also supported. Replace hyphens in the ID with underscores. An argument is only `{"field":"key"}`; arrange the list in constructor order. A qualified type has at most 12 components including its namespace. Up to 16 arguments per constructor or call. No caller-chosen output path or raw code fragment is allowed.
- `initialize` is an ordered list of up to 32 calls, each `{object,method,args}`, on a declared object. A method can be called with an empty argument list. Use these calls for explicit setup. A stateless feature may omit the entire descriptor rather than inventing a meaningless gain or object.
- All keys, names, methods and type-name components used as C++ identifiers are ordinary identifiers starting with an ASCII letter, at most 48 characters, no double underscores or C++ reserved words. Identifiers that would be unsafe or unrepresentable in saved projects are reserved as well. Feature IDs (including their generated underscore form) and field keys reject these names case-insensitively: `__proto__`, `constructor`, `prototype`, `password`, `passphrase`, `token`, `access_token`, `refresh_token`, `secret`, `credentials`, `api_key`, `module_bytes`, `binary`, `module.wasm`, and `sim_plugins`. For example, do not use `access-token` as a feature ID because its namespace would be `access_token`. A field named `port` is still valid. Unknown JSON keys, duplicate keys and references to missing fields or objects are rejected. Do not change a published version to change a default: publish a new semver and a new package digest.

## 3. Try the complete example

Run these from the public SDK root in a fresh working directory, or change the output directory names:

```sh
python3 scripts/rig_codegen.py simulator/rig-example/feature/files/include/pluslib_extensions/number-window-demo/rig_codegen.hpp --id number-window-demo --version 0.1.0
python3 scripts/feature_release.py add --id number-window-demo --version 0.1.0 --source simulator/rig-example/feature --out rig-stage
python3 scripts/feature_release.py check --index rig-stage/feature-manifest-v3.json --asset rig-stage/number-window-demo-0.1.0.zip
python3 scripts/native_case.py check simulator/rig-example/case.json
```

These commands validate shape, identity, source inventory and the candidate ZIP, not C++ behavior. A local candidate does not appear in the team app until it passes private review and is published to its encrypted depot. The SIM must support Rig schema 1; an older installer can ship the header as a harmless comment, but an older SIM won't show these fields.

## 4. Use it in Robot Rig and in your autonomous

Install/select the feature in an unlocked project; review its pin. Set the threshold to **5** and enable the check. Rig configuration overrides defaults in `config.rig_codegen.features["number-window-demo"]`; untouched fields retain their defaults. Generate/review the resulting C++ and keep custom logic in user-owned files. Missing or changed dependencies must be resolved rather than silently substituting an unrelated API.

For this example the generator exposes `robot::aero_features::number_window_demo::window`, defines the actual object with the configured threshold, and calls `window.setEnabled(true)` during setup. The generated header and definition belong to the generator. No tool edits the feature implementation to set this threshold. Your routine can use:

```cpp
#include "robot.hpp"

void robot::runAuto() {
    const auto& window = robot::aero_features::number_window_demo::window;
    if (window.allows(6.0)) {
        // User-owned autonomous behavior goes here.
    }
}
```

## 5. Prove the generated program and submit privately

Use the [generated-case example](../simulator/rig-example/case.json). Set `generate_rig:true`, supply the actual Rig configuration and put the observation logic in `files["src/autos.cpp"]`. Do not include a replacement main or generated headers. The example observes a reading above and a reading below the chosen minimum, so it fails if setup does not run **or** the generator uses the default threshold instead of the saved override.

The trusted private verifier must generate the firmware sources from the exact authenticated package/version, compile/link/run them in the isolated guest, and verify both the generated-run marker and the numeric observations. A prewritten equivalent C++ project or a green shape check is not equivalent. Also compile/link the **same generated** project on the real ARM toolchain with the supported V5 kernel headers and selected native archive(s). Even passing both gates does not verify timing or sensors on a physical robot. See [native runtime proof](NATIVE-RUNTIME.md), [simulation adapter proof](SIMULATION.md) and [private contribution instructions](../CONTRIBUTING.md). Keep real configuration, source and logs private.

**ARM proof, not a simulated substitute.** In a trusted private verification job, set both `AERO_QA_ARM_PROJECT` (a disposable, clean, supported PROS+LemLib template) and `AERO_QA_ARM_BINDIR` (the ARM GNU toolchain bin directory). Rerun for each supported kernel that you claim. A compatible verifier builds the generated project and only then records `rig_arm_linked: true`. Use `scripts/native_case.py verify case.json report.json --require-arm` in the SDK to reject a guest-only report. The default public SDK has no private compiler credentials and never uploads firmware. If a private runner lacks these toolchains, the guest pass is not an ARM pass; complete the separate ARM check before release.
