# SDK schema and package contract

This public contract documents **new isolated feature candidates**, not contents of the production catalog. The SDK is an offline, standard-library Python 3.9+ tool with no API credentials and no download, encryption or publication functionality. Production names/IDs, historical special overlay rules and private build inputs are not distributed with it.

## Structure

```text
private-contribution/
  extensions/
    number-window-demo/
      feature.json
      README.md
      tests/                       (optional)
      files/
        include/
          pluslib_extensions/number-window-demo/api.hpp
```

A compiled example has these exact isolated member paths instead:

```text
extensions/sample-mean-demo/
  feature.json
  README.md
  files/
    overlay/sample-mean-demo/include/pluslib/addons/sample-mean-demo/api.hpp
    overlay/sample-mean-demo/src/lemlib/addons/sample-mean-demo/mean.cpp
```

A helper uses `pluslib_extensions/api.hpp` in robot examples and its own actual `pluslib_extensions/<id>/api.hpp` in package-level tests. A native add-on uses the generated `pluslib/api.hpp` umbrella in robot code and its actual `pluslib/addons/<id>/api.hpp` in package tests. Never create the umbrella yourself. The engine composes matching archives and public headers and locally builds the selected compatible native packages as one profile rather than replacing the complete robot project.

## Feature recipe

```json
{
  "id": "sample-mean-demo",
  "kind": "native-additive",
  "name": "Sample Mean (fictional)",
  "description": "Computes a mean of input samples.",
  "header": "pluslib/addons/sample-mean-demo/api.hpp",
  "lemlib_versions": ["0.5.6"],
  "kernel_versions": ["4.2.1", "4.2.2"]
}
```

| Field | Rule |
| --- | --- |
| id | Lowercase ASCII, starts with a letter, single dashes between nonempty components, max 40 characters, not a reserved generic identifier/device name; actual catalog collision check is private. |
| kind | `helper` (header-only) or `native-additive` (isolated compiled feature). |
| name | Nonempty printable display name, max 80 characters, no leading/trailing whitespace. |
| description | What it actually does, nonempty printable text up to 400 characters. |
| header | Exactly the feature-owned public header path generated from kind and ID. |
| lemlib_versions / kernel_versions | Exact supported compatibility lists shown above. |
| requires / conflicts | Optional lists of unique feature IDs; no self-references or duplicate entries. |

Do not add fields, URLs, commands, downloaded build steps, install paths or compiler flags.

Version records use ascending `MAJOR.MINOR.PATCH` decimal numbers with no leading zero components, prerelease or suffix, each component ≤999999, with 0.0.1 as the first legal version. A feature kind may not change across versions. Use semantic-versioning intent; a break in compatibility requires review and documentation.

## Source archive

Only regular, nonempty source files in allowed directories are permitted. Each ≤1 MiB; total files ≤64 and ZIP ≤4 MiB. No symlinks, encrypted members, case collisions, file/directory collisions, path traversal, reserved device names, arbitrary destinations, executables, binary firmware or unknown file extensions. Use portable ASCII paths ≤200 characters.

Helpers allow .h and .hpp, plus exact designated LICENSE or NOTICE.md under their public directory. Native packages allow .h and .hpp in the public include directory and .cpp/.h/.hpp in their source directory. For native licensing keep notices with the contribution and in appropriate source comments as needed; do not insert extra unsupported archive members. The feature README and test files are outside the ZIP.

ZIP artifacts have sorted paths, ZIP_STORED compression, fixed timestamps and regular 0644 file modes. SHA-256 pins exact archive bytes and every member. The SDK compares exact bytes and checks the original source tree. Stage append-only records instead of hand-editing hashes.

## Candidate index

The committed `feature-manifest-v3.json` is an **empty local example**. The SDK emits `{"schema":3,"features":{"<id>":{"<version>":{...}}}}` for candidate builds. Every record has:

- metadata (exact validated recipe fields, apart from ID and relationships)
- size, sha256 and members (map of exact member path to SHA-256)
- requires, conflicts (sorted lists)
- two reserved legacy compatibility keys required for schema 3 compatibility: `motion_compat` = null and `tested_gains` = {}. They are inert for new isolated packages and must not be hand-edited.

The owner reconciles this candidate with the actual protected index. A local record is not proof that a feature exists, is authorized, is compatible with production, or has been published. This SDK deliberately does not validate private built-in overlays or accept any authoritative production index.

## Selection rules

A native feature can require other native features. The complete effective installation must include every required feature; removal of a required feature must be rejected while a dependent package remains. The relationship graph must have no cycle. Conflicts must reject either installation order, even if only one side declares it. Helpers cannot require dependencies. Don't declare the same ID as both required and conflicting. Each ID and all relationships are validated privately for production; unresolved IDs in the local index require explicit `--allow-external` and reviewer confirmation.

The command `check --select ID:VERSION --select ID:VERSION` checks exact local selections, refusing omissions/conflicts. It does not model native compiler/ABI behavior or simulate installation. Only official authorized test clients can validate actual installation.

## Command reference

```sh
python3 scripts/feature_release.py init --help
python3 scripts/feature_release.py add --help
python3 scripts/feature_release.py check --help
```

- `init --id --kind --name --description --out`: scaffolds a new directory with recipe, API, optional C++ implementation and README template. Repeat `--requires ID` and `--conflicts ID` for each relationship.
- `add --index PATH --id --version --source PATH --out PATH`: creates deterministic artifact and append-only local index. Source is the directory containing recipe, README and files; index defaults to the committed empty example. Use a new staging output path. `--allow-external` explicitly permits unresolved external feature IDs only for private review.
- `check --index PATH`: validates local schema and pinned record integrity. Repeat `--asset ZIP` to validate actual artifact bytes. Use `--prior PATH` to ensure all old records are untouched; `--verify-tree DIRECTORY` verifies a local contribution containing all latest indexed `extensions/<id>/` directories, and with a prior validates one new version per ID. Repeat `--select ID:VERSION` for a local dependency/conflict selection check. Use `--allow-external` only when needed for private owner review.

No SDK command publishes to GitHub, installs to a robot project, downloads protected information, or decrypts production catalog data.
