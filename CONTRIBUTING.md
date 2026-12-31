# Contributor guide

**Native simulator compatibility:** submit a [real C++ behavior case](docs/NATIVE-RUNTIME.md) alongside the separately pinned preview adapter. One does not replace the other.

Welcome! This public guide is sufficient to author an independently testable feature without access to the private production repository. The tools are offline and use a deliberately empty local index. Public feature submissions contain no code; the actual submission and review are private.

**Project credit:** Bird’s Aren’t Real (RECF Team 3796B). These are engineering guidelines; they do not authorize violating competition rules, third-party licenses, safety requirements or access controls. In particular, check current competition software/student-authorship rules before using code in a competition.

## 1. Choose the correct feature kind

- **helper**: header-only logic, math, a sensor-state utility or a game-specific mechanism. Use your own namespace inside `pluslib_extensions` and isolate all headers. Install only if the user wants it.
- **native-additive**: general-purpose compiled C++ for control, odometry, motion, math or other reusable robotics algorithms. Own a distinct subnamespace inside `lemlib::addons`. The user's `pluslib` namespace is an alias of `lemlib`, not a separate namespace to reopen.
- **Game-specific behavior** belongs in a dedicated helper, never in stock chassis code or as an undeclared native dependency.
- New features must not patch stock LemLib, change another package, modify the user's main source or configuration, ship shared umbrella headers, install arbitrary tools, or require scripts to run on the robot.
- Don't assume other add-ons are installed. Declare true prerequisites and incompatibilities explicitly.

All features are opt-in. Installing or including a feature must not activate motors or sensors, run a task, modify global settings, or disable stock functionality. Any operations must be explicitly configured and initiated by the user. Provide simple settings and safe failure behavior. In examples, make limits, disabling, timeout and cancellation clear. Avoid hardware actuation in code intended for unit tests.

## 2. Development environment

You need Python 3.9+, Git, a host C++ compiler with C++17 support, and for robot-native validation a supported Arm GNU toolchain and a test project for each PROS 4.2.1 and 4.2.2. Use vanilla LemLib 0.5.6 and avoid external downloads at runtime. Use exact line endings; on Windows clone with `git -c core.autocrlf=false clone ...`.

From this SDK checkout, scaffold into your own private contribution workspace:

```sh
python3 scripts/feature_release.py init \
  --id number-window-demo --kind helper \
  --name "Number Window (example only)" \
  --description "Checks whether a number is inside a range." \
  --out ../private-contribution/extensions/number-window-demo
```

If your ID might overlap a real feature, request a collision check privately. The public SDK cannot know all reserved production names or versions. Do not use terms implying endorsement or certification. See the [tutorial](docs/TUTORIAL.md) for a whole fictional contribution, and [schema contract](docs/SCHEMA.md) for exact paths and flags.

## 3. Implement and test

Replace all demonstration logic. Use the generated package-owned API header and a unique C++ namespace. Add tests outside `files/`, and never package tests, firmware binaries, telemetry, build outputs, other people's code without license, or your robot project's unrelated files.

Add configuration explicitly. Test common inputs, boundary conditions, invalid or unavailable sensor data, resets and cancellation where relevant. Record timing assumptions, units and safety constraints. Validate in a separate stock robot project. For a native feature, build and link both supported PROS kernels with matching headers; do not rely solely on host compilation or claims of hardware results. Do not upload experimental firmware automatically.

Update the README in your feature directory:

1. Purpose, what it does and does not do, inputs/outputs and intended hardware.
2. Setup (include, configuration, prerequisite declarations, explicit activation).
3. API signatures, every parameter, types, units, limits, defaults, coordinate frames, examples, error handling.
4. A **Tuning & calibration** section for each configuration. Document recommended initial settings, how to obtain measurements, step-by-step parameter adjustment, signs of trouble, boundary cases, verification, safe stop and troubleshooting. If no tuning is needed, explain why.
5. Tests with exact reproducible commands, expected output and actual results. Label host/simulation and ARM builds honestly; distinguish physical hardware trials.
6. Authors and third-party credits/licensing.

## 4. Dependencies and conflicts

Declare only real feature-ID relationships. A native feature can require another native feature. Helpers cannot declare prerequisites under the current schema. Conflicts apply between either type and must be respected in both installation orders. No automatic replacement of a conflicting package is permitted.

```json
{"requires": ["sample-mean-demo"], "conflicts": ["alternate-demo"]}
```

Those IDs are invented. They must never be published as real features just because they are used in this guide.

Your local index normally must include the named IDs. If you already have permission to reference a private production dependency whose metadata is unavailable in the public SDK, use `--allow-external` for candidate creation/check; it explicitly marks unresolved dependencies/conflicts for private maintainer review. This flag is not an authorization, and the owner must verify the entire actual graph before acceptance. Do not publish a private feature ID or metadata in a public issue. See [schema details](docs/SCHEMA.md#selection-rules).

## 5. Package and verify the candidate

Create source ZIP and local pins inside a private staging directory. Avoid committing ZIPs if the recipient can regenerate them from the exact checked-in source bytes. The [tutorial](docs/TUTORIAL.md) contains full commands for a helper, a compiled feature, a relation test, and a version update.

```sh
python3 scripts/feature_release.py add \
  --id number-window-demo --version 0.1.0 \
  --source ../private-contribution/extensions/number-window-demo \
  --out ../private-staging/number-window-demo-0.1.0
python3 scripts/feature_release.py check \
  --index ../private-staging/number-window-demo-0.1.0/feature-manifest-v3.json \
  --prior feature-manifest-v3.json \
  --asset ../private-staging/number-window-demo-0.1.0/number-window-demo-0.1.0.zip \
  --verify-tree ../private-contribution
```

`--verify-tree` compares the latest version of each item in the local index with the matching private source folder. Keep only those feature directories in your candidate tree. Use an increasing numeric version: patch for compatible fixes, minor for compatible additions, major for intentionally breaking changes. Do not overwrite old records. The owner may assign a different non-colliding ID or release version after private reconciliation; that requires regenerating the exact artifact and reviewing it again.

## 6. Required AERO Addons SIM compatibility

Every new feature or revised feature version must provide a reviewed simulation adapter pinned to the exact native feature package ZIP. Follow [the SIM adapter guide](docs/SIMULATION.md) for descriptor, restricted WebAssembly ABI, preflight and packaging. Keep the native package unchanged; the adapter is an independently versioned private candidate. Run the mandatory `simulation_release.py submission-check` command with the exact feature ZIP and sidecar as shown in the SIM guide. Include both candidates and actual implementation tests with your submission. Missing or falsely claimed compatibility is a release blocker. The maintainer verifies and runs the sidecar in the sandboxed simulator, and seals an append-only encrypted adapter catalog and payloads separately from the existing native packages. Never publish plaintext or arbitrary host-executable files.

## 7. Private submission and review

1. On GitHub, choose **New repository**, select your own account as owner, use a neutral name such as `private-submission-01`, select **Private**, and create it. Never include the feature's actual name, ID, algorithm or scope in the repository name or description. Before pushing, verify GitHub lists its visibility as Private. Keep the feature in `extensions/<id>/` with `feature.json`, `README.md`, `files/` and separate tests. Include your candidate index (not the production catalog), exact-version SIM adapter candidate and test commands/results, explicit notes about unresolved dependencies and license/credits. Keep passwords, tokens, personally identifiable telemetry and unrelated project code out of commits and logs.
2. From your feature workspace, initialize Git (or clone the new repository), commit the intended files and push to the neutral private repository. For example (replace YOUR-ACCOUNT with your own account):

   ```sh
   cd ../private-contribution
   git init -b main
   git add extensions/
   git commit -m 'Prepare private review submission'
   git remote add origin https://github.com/YOUR-ACCOUNT/private-submission-01.git
   git push -u origin main
   ```

   Keep private test evidence and the local candidate index in this repo as reviewed files. If you initialized on GitHub already, clone it instead of attempting to replace its history. Open a pull request inside your own private repository if you wish to show a focused diff.
3. Open your private repository on GitHub. Click **Settings → Collaborators (or Collaborators and teams / Manage access) → Add people**, search for and select the verified **Official-3796B** account, and send the invitation. Use the minimum review access your GitHub account supports. If a teammate is explicitly designated, use their verified account instead. Do not invite unverified accounts.
4. In this SDK's public GitHub repository, click **Issues → New issue → Request private feature review**. Leave the generic issue title `Private contribution review request` unchanged. Use only a generic summary such as “Private review ready; invitation sent.” Do not reveal the feature name, ID, purpose or scope before owner review. Include your GitHub username, a generic acknowledgement that the private invitation was sent, and no private repository link unless its entire path is neutral and it is actually needed for review. A private GitHub URL still reveals its repository slug; the invitation is preferable. GitHub public issues (including comments and attachments) are visible to everyone. Never paste code, algorithms, actual feature names/IDs, repo links with revealing names, build outputs, private catalog excerpts, hashes of production source, or passwords there. For detailed information, write it in the private repository.
5. An authorized maintainer reviews the private source, runs the independent authoritative tests with the official private SDK/actual catalog, checks all IDs/versions and dependencies/conflicts, and requests changes privately. The review request is not release approval. Revisions remain on your private branch until reviewed.
6. After acceptance, the authorized owner imports the exact approved source (with your authorship and license notices intact) into the private production repository. Review access to your submission does not give you access to other private packages. The owner regenerates and checks the official pins/relationship graph, validates clean installs, updates/removal and ARM builds, and prepares the protected documentation, including your feature's dedicated API and tuning instructions.
7. The owner alone publishes the revised encrypted catalog/packages to the official distribution channel. The owner tests both incorrect and correct password outcomes and the actual release clients. Do not publish plaintext packages, plaintext official catalog, private docs or passwords from a contribution branch or build workflow. Do not change security settings to test release code.
8. The released Marketplace discovers the new feature after successful authentication. The application itself need not be republished for an ordinary schema-compatible feature. Users choose individual features and authorize the changes to their projects.

This public process deliberately does **not** open a public PR with code or grant write access to the production repository. If you already have authorized access to the private Depot, use an isolated feature branch and private PR there; keep normal owner review requirements. Do not link sensitive private files from a public PR.

## Review checklist

- One independently optional feature or one explicit version update; stock project unchanged when unused.
- Only supported source directories, documented namespace, actual API and complete README including tuning.
- No external runtime dependency or undeclared compile prerequisites.
- Mandatory local `submission-check` passes; native-only or mismatched candidates are not complete.
- Required SIM adapter describes real API behavior, exact feature version/ZIP hash and has passed bounded runtime tests.
- Candidate archives reproducible; every local record/asset/source verified. Tests do not execute unknown downloaded scripts.
- Required/conflicting selections and removal behavior documented; private owner validates actual graph and package identity.
- Host and ARM test results recorded accurately; no unauthorized hardware upload or competition-policy claims.
- Upstream licenses and authorship preserved; no secrets or sensitive project data in code or logs.
- Private repo access invitation sent; actual source and metadata never posted publicly.

## Contribute to the SDK tooling itself

Use this public repo's normal issues or pull requests for improvements to the generic SDK, synthetic test fixtures and public tutorials. Such PRs **must not** include real feature data or confidential information. They are separate from real feature submissions and reviewed normally.

### Make a feature configurable in Robot Rig

For configurable features, follow the [Robot Rig → generated C++ tutorial](docs/RIG-CODEGEN.md). It includes a complete fictional C++ package, a saved override and a generated-program behavior case. Stateless features may omit the Rig descriptor.

### SIM 0.4 submission checklist: Robot Rig and localization

Read the [Rig configuration and localization guide](docs/RIG-CODEGEN.md#sim-04-choose-where-your-add-on-belongs) and run the [fictional provider](simulator/rig-localization-example/feature/README.md). Decide independently: does the feature need a configuration panel, and does it supply a localization method? Declare only the appropriate optional capabilities inside the pinned, comment-only descriptor. Keep physical device declarations in Devices, not in a second feature-specific port table. State your minimum SIM version.

For a provider, include both selected and installed-but-unselected cases with numeric evidence. Verify that removal/invalid pins do not leave a functioning-looking provider; never claim new preview physics from a label. Include one method-specific tuning guide explaining coordinate frame, offsets, units, calibration, rejection/disable conditions and real-world verification. A fictional method is public; your real source, names, methods, notes and published archive keys remain private.
