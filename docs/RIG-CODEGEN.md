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

## SIM 0.4: choose where your add-on belongs

A device port is a hardware fact; an estimator is a way of interpreting measurements. Do not declare a second copy of a distance sensor in Optional Configs just to put a filter on it. The author supplies capabilities, not a new application tab or arbitrary executable UI.

| Robot Rig section | User defines | Feature author's responsibility |
| --- | --- | --- |
| Devices | The physical motors, smart/ADI devices, ports, direction, and mounts, once | Reference the project's devices using supported APIs. Do not claim ports in metadata. |
| Chassis | Which existing devices form the drivetrain and odometry; chassis geometry and controller settings | Do not reconstruct the chassis inside your feature. |
| Localization | **One selected method.** Stock odometry is available without installing an add-on. Additional choices come only from selected, authenticated packages. | If the package supplies a method, declare it. Installing it is not selecting it. Do not take ownership of pose in a global constructor or unconditional initializer. |
| Optional Configs | Parameters for the installed add-ons that request configuration: for example, offsets, gates or gains | Describe labeled typed fields and defaults. A feature may expose settings without providing a localizer, a localizer without settings, both or neither. |

### Declare configuration and localization independently

Keep the wrapper, schema number, identity and original required keys. Inside the JSON, two **optional** members extend the v1 descriptor for SIM 0.4. A SIM that only understands the earlier strict schema is not guaranteed to accept a descriptor with these new keys. Clearly mark your minimum supported SIM release in the feature guide; older published pins remain usable, not retroactively modified.

- `requires_config`: Boolean. Omitted means “show configuration if fields exist.” Explicit `false` requires no fields; silently hiding declared inputs is rejected. `true` may have no fields if the add-on needs setup using existing components, but explain that setup instead of promising nonexistent inputs. This flag controls presentation, **not** installation, activation, dependencies or verification.
- `localization_methods`: zero to eight entries; omitted means none. Each entry has `id`, `label`, and `mode`. Optional `initialize` contains up to 32 typed calls using the same grammar as the top-level list. The complete comment still has a 16 KiB limit. A method's ID is the feature ID or that ID plus a hyphen and a suffix; use lowercase ASCII components separated by single hyphens, at most 80 characters total. `odometry` is reserved. IDs must be unique; labels are 1–80 single-line printable ASCII characters and cannot be all spaces. Use IDs for saved selections, not translated labels.
- Choose `mode: "wall-reset"`, `"ekf"` or `"mcl"` **only when your behavior matches that existing SIM model**. Choosing an enum is not implementing your algorithm. For a different estimator use `"native-only"`: real C++ and its private verification can still run; the guarded preview explicitly reports that it uses odometry only, not this native estimator. Unsupported/bogus modes are rejected. This contract does not add a new continuous preview physics primitive just by naming it. A compatible new native provider can appear without a SIM rebuild; a new built-in physics mode needs engine support.
- `initialize` at the descriptor root runs for an installed, selected **package** during Rig initialization. A method's own `initialize` runs **only if that particular localization choice is selected**. Constructors and unconditional init must leave pose ownership inactive. Follow the normal package relationship rules for hard dependencies or install-time conflicts; these are distinct from picking one active localizer.

### A runnable fictional provider, from source to Robot Rig

[Beacon Offset Demo](../simulator/rig-localization-example/feature/) takes an existing estimated X and an independently supplied X measurement. When activated it returns measured X + a configured offset; otherwise it returns estimated X unchanged. It is a programming example, not an odometry algorithm or a model of a real field sensor. Its descriptor's optional members are:

```json
{
  "requires_config": true,
  "localization_methods": [{
    "id": "beacon-offset-demo-snap",
    "label": "Beacon X correction (demo)",
    "mode": "native-only",
    "initialize": [{"object":"beacon","method":"enable","args":[]}]
  }]
}
```

This is a fragment, not the entire file. See the [complete descriptor](../simulator/rig-localization-example/feature/files/include/pluslib_extensions/beacon-offset-demo/rig_codegen.hpp), the [real C++ constructor/methods](../simulator/rig-localization-example/feature/files/include/pluslib_extensions/beacon-offset-demo/api.hpp), and the [tuning and limitations](../simulator/rig-localization-example/feature/README.md). The descriptor declares `offsetIn` (inches), a `beacon` object, and **empty unconditional init**. The user's selected mode, not the package's presence, enables the object. No C++ text, URLs, shell commands, credentials or unverified package labels belong in descriptors or saved projects.

```sh
python3 scripts/rig_codegen.py simulator/rig-localization-example/feature/files/include/pluslib_extensions/beacon-offset-demo/rig_codegen.hpp --id beacon-offset-demo --version 0.1.0
python3 scripts/feature_release.py add --id beacon-offset-demo --version 0.1.0 --source simulator/rig-localization-example/feature --out beacon-stage
python3 scripts/feature_release.py check --index beacon-stage/feature-manifest-v3.json --asset beacon-stage/beacon-offset-demo-0.1.0.zip
python3 scripts/native_case.py check simulator/rig-localization-example/case.json
python3 scripts/native_case.py check simulator/rig-localization-example/odometry-case.json
```

1. **Author and validate locally.** Build/test the real API and private SIM companion; stage in fresh directories. Those commands alone do not publish or register a feature. Submit sources, ZIP, cases, docs, compatibility and license for private review. Keep production identities, labels, assets and manifests off the public SDK.
2. **Select an authenticated pin.** In a SIM project, first check Localization with no feature selected: odometry only. Once installed and selected, the provider appears via its verified package. An entry existing in the catalogue, a copied label, or an old saved choice must not grant access to the feature.
3. **Set parameters first, then choose a method.** Enter `offsetIn = 3` under Optional Configs and select **Beacon X correction (demo)** under Localization. The file stores values under `config.rig_codegen.features["beacon-offset-demo"]` and the one active method in `config.rig_codegen.localization_choice`. When unset, the new selection defaults to odometry. Reopen the saved project under the same authenticated pins. If a selected dependency/provider is no longer installed or its pin is invalid, explicitly restore or reselect; never treat the missing method as successful execution.
4. **Review the generated C++.** A new project has five editable implementation files: `src/robot_config.cpp` for physical device definitions; `src/chassis_config.cpp` for LemLib chassis/odometry; `src/depot_config.cpp` for add-on objects and selected initialization; `src/main.cpp` for lifecycle and user functions; `src/autos.cpp` for your routine. Companion headers expose declarations; `robot.hpp` is the umbrella. The three config modules can be regenerated; review or preserve manual edits before replacing generated regions. Main and autos are seeded once. Do not put robot behavior in a contributed descriptor.
5. **Test both branches using identical user code.** With estimated X=10 in, measured X=20 in and +3 in offset: selected provider → `active=1, x=23`; odometry with provider installed but unselected → `active=0, x=10`. Use the two case files above in your approved native verifier. The protected reviewer also checks install/remove, invalid saved selection, compatibility with other selected packages and no change to unrelated pins. A normal odometry-only project without the example should also generate successfully. Run actual generated guest C++ and supported ARM links: a valid descriptor is not evidence the C++ works. Never claim physical tuning from these synthetic values.
6. **Publish immutably.** Attach a new semver/digest and corresponding simulation proofs for a changed descriptor. The private maintainer verifies, encrypts and adds it through the normal depot pipeline. Do not republish an existing archive at the old hash, change encryption, expose the production inventory, or require every user to update the app to discover a compatible new provider.

**Private submission filenames.** Use `case.json` for the first selected method, `odometry-case.json` for the same installed but inactive package, and `method-<id>.json` for each additional declared method. For each control keep the same robot, source, measurements, field and settings; change only `localization_choice` and the expected observations. Include a shared numeric observation that distinguishes active from inactive even after tolerance. The private gate verifies the set of cases against the authenticated descriptor, not a list in a pull request description.
