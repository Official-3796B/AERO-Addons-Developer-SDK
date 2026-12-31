# AERO Addons Developer SDK

**Robot Rig:** [Expose typed settings and generate C++ setup](docs/robot-rig.html) with the fictional threshold example.

**Native simulator compatibility:** submit a [real C++ behavior case](docs/NATIVE-RUNTIME.md) alongside the separately pinned preview adapter. One does not replace the other.

Create optional C++ add-ons for LemLib/VEX V5. **Open SDK, private production features.** Maintained by Bird’s Aren’t Real (RECF Team 3796B).


## Start here

**[Read the complete Developer SDK documentation website](https://official-3796b.github.io/AERO-Addons-Developer-SDK/)** for the full development workflow, C++ examples, schema, tests, tuning documentation and private submission. The website is also included as static pages under `docs/` in the repository.

1. Read [Contributing](CONTRIBUTING.md) and the [SDK tutorial](docs/TUTORIAL.md).
2. Install Git and Python 3.9+; the SDK is standard-library-only. A host C++17 or newer compiler is recommended for development tests. Robot-native implementation testing needs the supported Arm GNU toolchain and disposable VEX V5 projects.
3. Clone this public repository and enter it. Work in a separate **private contribution checkout**, not the SDK repository.
4. Use the quickstart below. See the [schema/API contract](docs/SCHEMA.md) for supported flags, headers and compatibility.
5. Build the **required SIM adapter** using the [simulation adapter guide](docs/SIMULATION.md) and run the mandatory `submission-check` against both private candidates pinned to your exact feature ZIP.
6. Submit the source privately using the [submission procedure](CONTRIBUTING.md#private-submission-and-review). Never post actual feature source or a production catalog in the public repository.

## Quickstart

From the SDK root, run these in a terminal (macOS/Linux; Windows Git Bash works too, use `py -3` if necessary). The illustrative ID is intentionally fictional and has no association with production packages.

```sh
python3 scripts/feature_release.py init \
  --id number-window-demo --kind helper \
  --name "Number Window (example only)" \
  --description "Checks whether a number is inside a range." \
  --out ../private-contribution/extensions/number-window-demo
```

Edit `feature.json`, the generated C++ files, and the README. Create a new version and verify all source bytes and the resulting pinned index:

```sh
python3 scripts/feature_release.py add \
  --id number-window-demo --version 0.1.0 \
  --source ../private-contribution/extensions/number-window-demo \
  --out ../private-staging/number-window-demo-0.1.0

python3 scripts/feature_release.py check \
  --index ../private-staging/number-window-demo-0.1.0/feature-manifest-v3.json \
  --asset ../private-staging/number-window-demo-0.1.0/number-window-demo-0.1.0.zip \
  --verify-tree ../private-contribution
```

This is a **local candidate**, not a trusted public release. Only the private maintainer can reconcile its identity, version, requirements and conflicts against the actual catalog, verify compatibility, review source, regenerate the production record, and release encrypted updates. You cannot publish a new add-on by changing this empty public example index.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Tests include synthetic simulation adapter ABI preflight and deterministic sidecar packaging. Tests exercise deterministic archive construction, feature definitions, local dependencies/conflicts, append-only versions, and rejected layouts. If `c++` is available, they compile and run two fictional demonstration implementations on the host. Host tests do not replace VEX hardware or actual ARM tests.

## Compatibility

The public SDK emits new isolated source-only schema-3 candidate records for LemLib 0.5.6 and PROS V5 kernels 4.2.1 and 4.2.2. Native code is optionally compiled on demand in the user's project. Header-only helpers are also fully optional. The SDK does not include the production app, compiler, protected catalog, existing feature source, private validation history or encryption credentials. Use the normal Marketplace for authorized installations.

## License and credit

[MIT license](LICENSE) and [project notice](NOTICE.md). Preserve original authorship, notices, and upstream terms. This independently maintained project is not endorsed by LemLib, PROS, VEX or RECF.

For configurable features, follow the [Robot Rig → generated C++ tutorial](docs/RIG-CODEGEN.md). It includes a complete fictional C++ package, a saved override and a generated-program behavior case. Stateless features may omit the Rig descriptor.

For SIM 0.4, see [configurable Robot Rig features and localization providers](https://official-3796b.github.io/AERO-Addons-Developer-SDK/robot-rig.html#provider), including a complete fictional C++ example, selection tests and the five editable project modules. The public SDK contains no private packages.
