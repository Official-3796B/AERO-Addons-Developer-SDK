#!/usr/bin/env python3
"""Offline PlusLib SDK for new, isolated feature contributions and local candidate records.

This is NOT a production catalog, release client, installer, or maintainer signing tool.
It reads only explicitly selected local inputs. Published versions are reconciled privately.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import zipfile

import rig_codegen

ROOT = Path(__file__).resolve().parents[1]
INDEX = "feature-manifest-v3.json"
MAX_INDEX = 2 * 1024 * 1024
MAX_PACKAGE = 4 * 1024 * 1024
MAX_FILE = 1024 * 1024
MAX_FEATURES = 128
SHA = re.compile(r"[0-9a-f]{64}\Z")
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")
TAG = re.compile(r"(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\Z")
WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", "CLOCK$"} | {
    f"{prefix}{i}" for prefix in ("COM", "LPT") for i in range(1, 10)
}
GENERIC_RESERVED = {"stock", "api", "lemlib", "pluslib", "pluslib-extensions"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(raw):
    def pairs(items):
        obj = {}
        for k, v in items:
            require(k not in obj, "Duplicate JSON key.")
            obj[k] = v
        return obj
    return json.loads(raw, object_pairs_hook=pairs)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def portable(path):
    require(isinstance(path, str) and path.isascii() and 0 < len(path) <= 200,
            "Invalid portable source path.")
    for part in path.split("/"):
        require(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part) is not None and
                not part.endswith(".") and part.split(".")[0].upper() not in WINDOWS_RESERVED,
                "Unsafe source path.")
    return path


def slug(value):
    require(isinstance(value, str) and 0 < len(value) <= 40 and ID.fullmatch(value) and
            value not in GENERIC_RESERVED, "Invalid or reserved feature ID.")
    portable(value)
    rig_codegen.feature_namespace(value)
    return value


def version(value):
    require(isinstance(value, str) and TAG.fullmatch(value) and value != "0.0.0",
            "Use a numeric version of at least 0.0.1.")
    return tuple(map(int, value.split(".")))


def relations(value, values):
    require(isinstance(values, list) and len(values) <= 127, "Invalid relationship list.")
    for target in values:
        slug(target)
        require(target != value, "Cannot require or conflict with itself.")
    require(len(values) == len(set(values)), "Duplicate relationship ID.")
    return sorted(values)


def definition(value, kind, name, description):
    slug(value)
    require(kind in ("helper", "native-additive"), "Only isolated helper or native-additive new features are supported.")
    require(all(isinstance(x, str) and 0 < len(x) <= lim and x == x.strip() and x.isprintable()
                for x, lim in ((name, 80), (description, 400))), "Invalid display metadata.")
    header = f"pluslib_extensions/{value}/api.hpp" if kind == "helper" else f"pluslib/addons/{value}/api.hpp"
    return {"kind": kind, "name": name, "description": description, "header": header,
            "lemlib_versions": ["0.5.6"], "kernel_versions": ["4.2.1", "4.2.2"]}


def recipe(value, raw):
    require(isinstance(raw, dict) and raw.get("id") == value, "Recipe ID must match directory and requested ID.")
    meta = {k: v for k, v in raw.items() if k not in ("id", "requires", "conflicts")}
    require(meta == definition(value, meta.get("kind"), meta.get("name"), meta.get("description")),
            "Unsupported recipe field, include path or compatibility scope.")
    req, con = relations(value, raw.get("requires", [])), relations(value, raw.get("conflicts", []))
    require(not set(req) & set(con) and (meta["kind"] != "helper" or not req),
            "Conflicting relationships; only native features can require other native features.")
    return meta, req, con


def verify_inventory(value, kind, members):
    require(isinstance(members, dict) and 0 < len(members) <= 64 and
            all(isinstance(h, str) and SHA.fullmatch(h) for h in members.values()),
            "Invalid feature source inventory or checksum.")
    header = f"include/pluslib_extensions/{value}/" if kind == "helper" else f"overlay/{value}/include/pluslib/addons/{value}/"
    source = f"overlay/{value}/src/lemlib/addons/{value}/"
    require(header + "api.hpp" in members, "Missing isolated feature API header.")
    spellings, objects = {}, set()
    for name in members:
        portable(name)
        if name.startswith(header):
            leaf = name[len(header):]
            require(leaf.endswith((".h", ".hpp")) or (kind == "helper" and leaf in ("LICENSE", "NOTICE.md")),
                    "Only public C++ headers (and designated helper notices) belong here.")
        elif kind == "native-additive" and name.startswith(source):
            require(name.endswith((".cpp", ".hpp", ".h")), "Only native C++ source files belong here.")
            if name.endswith(".cpp"):
                obj = name.replace("/", "_").casefold()
                require(obj not in objects, "Two native source files collide at compilation.")
                objects.add(obj)
        else:
            raise ValueError("Feature writes outside its isolated directory.")
        parts = name.split("/")
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            require(spellings.setdefault(prefix.lower(), prefix) == prefix, "Conflicting filename case.")
            require(prefix == name or prefix not in members, "File/directory collision.")


def linked(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def is_plain(path, directory=False):
    st = path.lstat()
    return not linked(st) and (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode))


def read_plain(path, limit):
    require(is_plain(path), f"Not a regular unlinked file: {path}")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    require(0 < len(data) <= limit, f"File exceeds size limit or is empty: {path}")
    return data


def source_files(root):
    require(is_plain(root, directory=True), "Select a real unlinked source directory.")
    data = {}
    for base, dirs, names in os.walk(root):
        for name in dirs:
            require(is_plain(Path(base) / name, directory=True), "Linked directories are not allowed.")
        for name in names:
            path = Path(base) / name
            key = path.relative_to(root).as_posix()
            portable(key)
            require(len(data) < 64, "Too many source files.")
            data[key] = read_plain(path, MAX_FILE)
    require(data and sum(map(len, data.values())) < MAX_PACKAGE, "Feature source exceeds its bounds.")
    return data


def canonical_zip(data):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", allowZip64=False) as archive:
        for name, blob in sorted(data.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, blob)
    result = out.getvalue()
    require(len(result) <= MAX_PACKAGE, "Source ZIP exceeds the maximum size.")
    return result


def record(value, tag, feature):
    version(tag)
    require(is_plain(feature, directory=True), "Use a real feature directory.")
    rawmeta = read_json(read_plain(feature / "feature.json", 4096))
    meta, req, con = recipe(value, rawmeta)
    guide = read_plain(feature / "README.md", 65536).decode("utf-8")
    require(guide.strip(), "Every contribution needs a nonempty README.md.")
    data = source_files(feature / "files")
    rig_codegen.verify_members(data, value, tag, meta["kind"])
    members = {name: sha(blob) for name, blob in data.items()}
    verify_inventory(value, meta["kind"], members)
    raw = canonical_zip(data)
    # These two compatibility placeholders are required by schema 3 but unused for new isolated IDs.
    return {"size": len(raw), "sha256": sha(raw), "members": members,
            "metadata": meta, "requires": req, "conflicts": con,
            "motion_compat": None, "tested_gains": {}}, raw


def validate_record(value, tag, row):
    slug(value); version(tag)
    require(isinstance(row, dict) and set(row) == {
        "size", "sha256", "members", "metadata", "requires", "conflicts",
        "motion_compat", "tested_gains"
    }, "Invalid local candidate record.")
    require(isinstance(row["metadata"], dict), "Invalid metadata.")
    meta, req, con = recipe(value, {"id": value, **row["metadata"], "requires": row["requires"], "conflicts": row["conflicts"]})
    require(meta == row["metadata"] and req == row["requires"] and con == row["conflicts"], "Record metadata or relationship lists are not canonical.")
    require(row["motion_compat"] is None and row["tested_gains"] == {}, "Reserved maintainer compatibility fields must be empty.")
    require(type(row["size"]) is int and 0 < row["size"] <= MAX_PACKAGE and
            isinstance(row["sha256"], str) and SHA.fullmatch(row["sha256"]), "Invalid archive size or hash.")
    verify_inventory(value, row["metadata"]["kind"], row["members"])


def latest(rows):
    return max(rows, key=version)


def validate_index(raw, allow_external=False):
    obj = read_json(raw)
    require(isinstance(obj, dict) and set(obj) == {"schema", "features"} and
            type(obj["schema"]) is int and obj["schema"] == 3 and isinstance(obj["features"], dict) and
            len(obj["features"]) <= MAX_FEATURES, "Not a schema-3 local development index.")
    idx = obj["features"]
    edges, unresolved = {}, set()
    for value, rows in idx.items():
        slug(value)
        require(isinstance(rows, dict) and 0 < len(rows) <= 128, "Invalid local version list.")
        edges[value] = set()
        for tag, row in rows.items():
            validate_record(value, tag, row)
            edges[value].update(row["requires"])
        require(len({r["metadata"]["kind"] for r in rows.values()}) == 1, "Feature kind changed between versions.")
    for value, rows in idx.items():
        for row in rows.values():
            missing = set(row["requires"] + row["conflicts"]) - set(idx)
            unresolved.update(missing)
            for dep in row["requires"]:
                if dep in idx:
                    require(idx[dep][latest(idx[dep])]["metadata"]["kind"] == "native-additive",
                            "A locally known required feature must be native.")
    require(allow_external or not unresolved, "Unresolved relationships; use --allow-external only for private owner review.")
    done, active = set(), set()
    def cycle(value):
        if value in done or value not in edges:
            return
        require(value not in active, "Cyclic local feature dependency.")
        active.add(value)
        for dep in edges[value]:
            cycle(dep)
        active.remove(value)
        done.add(value)
    for value in edges:
        cycle(value)
    return obj, unresolved


def append_only(old, new):
    for value, rows in old["features"].items():
        require(all(new["features"].get(value, {}).get(tag) == row for tag, row in rows.items()),
                "Prior local candidate records cannot be overwritten or removed.")


def verify_selection(index, values):
    selected = {}
    for value in values:
        feature_id, separator, tag = value.partition(":")
        require(separator and feature_id not in selected, "Select each feature at most once using ID:VERSION.")
        slug(feature_id); version(tag)
        require(tag in index["features"].get(feature_id, {}), "Unknown selected local feature version.")
        selected[feature_id] = index["features"][feature_id][tag]
    for feature_id, row in selected.items():
        require(set(row["requires"]) <= set(selected), f"Missing required feature for {feature_id}.")
        require(not set(row["conflicts"]) & set(selected), f"Conflicting selected feature for {feature_id}.")
    print(f"Validated exact local selection of {len(selected)} feature(s).")


def write_new(path, data):
    if path.exists() or path.is_symlink():
        require(is_plain(path) and path.read_bytes() == data, "Refusing to replace different existing output.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)


def scaffold(out, value, kind, name, description, req, con):
    meta = definition(value, kind, name, description)
    req, con = relations(value, req), relations(value, con)
    require(not set(req) & set(con) and (kind != "helper" or not req), "Invalid relationship declaration.")
    out.mkdir(parents=True, exist_ok=True)
    require(is_plain(out, directory=True) and not any(out.iterdir()), "Use an empty scaffold directory.")
    entry = meta["header"]
    ns = "feature_" + value.replace("-", "_")
    qualified = f"pluslib_extensions::{ns}" if kind == "helper" else f"lemlib::addons::{ns}"
    in_project = "pluslib_extensions/api.hpp" if kind == "helper" else "pluslib/api.hpp"
    user_ns = qualified if kind == "helper" else f"pluslib::addons::{ns}"
    path = f"include/{entry}" if kind == "helper" else f"overlay/{value}/include/{entry}"
    body = (f"#pragma once\n\nnamespace {qualified} {{\n"
            + ("constexpr double midpoint(double low, double high) { return low + (high - low) / 2; }\n" if kind == "helper"
               else "double midpoint(double low, double high);\n") + "}\n")
    write_new(out / "files" / path, body.encode())
    if kind == "native-additive":
        src = (f'#include "{entry}"\nnamespace {qualified} {{\n'
               "double midpoint(double low, double high) { return low + (high - low) / 2; }\n}\n")
        write_new(out / "files" / f"overlay/{value}/src/lemlib/addons/{value}/midpoint.cpp", src.encode())
    write_new(out / "feature.json", encode({"id": value, **meta, **({"requires": req} if req else {}),
                                           **({"conflicts": con} if con else {})}))
    text = f"""# {name}

{description}

## Setup and API

Replace this demonstration with your actual optional behavior. In a robot project after installation:

```cpp
#include "{in_project}"
double example = {user_ns}::midpoint(1.0, 5.0);
```

Package-level tests include `{entry}` directly. Document the actual method, argument types, units, defaults, configuration, dependencies, errors and return values.

## Tuning and calibration

Describe each parameter, units, valid range, initial settings, data collection and tuning sequence. Explain how to verify stability and define a safe stop condition. If tuning is not applicable, say why.

## Assumptions and limits

State hardware requirements, invalid inputs, control ownership, failure handling, optional activation and limitations. No hardware should move merely because a header is included or feature installed.

## Tests

Record reproducible host tests and representative compile/link results for both supported robot kernels. Record hardware validation only if performed. Explain what remains unverified.

## Credit and licensing

List authors, upstream sources, relevant licenses and notices. Do not include credentials, production package files, team-specific robot code or unrelated third-party assets.
"""
    write_new(out / "README.md", text.encode())


def verify_archive(path, row, value, tag):
    data = read_plain(path, MAX_PACKAGE)
    require(len(data) == row["size"] and sha(data) == row["sha256"], "Archive hash or size mismatch.")
    with zipfile.ZipFile(io.BytesIO(data)) as arch:
        infos = arch.infolist()
        require(len(infos) == len(row["members"]) and set(i.filename for i in infos) == set(row["members"]),
                "ZIP source inventory differs or has duplicates.")
        entries = {}
        for info in infos:
            require(info.orig_filename == info.filename and info.compress_type == zipfile.ZIP_STORED and
                    not (info.flag_bits & 1) and not info.is_dir() and
                    stat.S_IFMT(info.external_attr >> 16) == stat.S_IFREG and
                    not (info.external_attr & 0x400) and 0 < info.file_size == info.compress_size <= MAX_FILE,
                    "Unsafe archive entry.")
            blob = arch.read(info)
            require(sha(blob) == row["members"][info.filename], "Member checksum mismatch.")
            entries[info.filename] = blob
        rig_codegen.verify_members(entries, value, tag, row["metadata"]["kind"])
        require(canonical_zip(entries) == data, "ZIP is not the reproducible SDK artifact.")


def verify_tree(directory, index, prior):
    root = directory / "extensions"
    require(is_plain(root, directory=True), "Missing real extensions/ directory.")
    rows = index["features"]
    found = set()
    for feature in root.iterdir():
        require(is_plain(feature, directory=True) and feature.name in rows,
                "Unexpected feature directory.")
        value = feature.name
        tag = latest(rows[value])
        require(record(value, tag, feature)[0] == rows[value][tag], "Source tree does not reproduce its local pin.")
        found.add(value)
    require(found == set(rows), "Missing locally indexed feature directory.")
    if prior:
        for value, versions in rows.items():
            new = set(versions) - set(prior["features"].get(value, {}))
            require(not new or new == {latest(versions)}, "Stage one new version per feature per review.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    init = cmds.add_parser("init", help="Create isolated C++ source, recipe and guide template.")
    init.add_argument("--id", required=True)
    init.add_argument("--kind", choices=["helper", "native-additive"], required=True)
    init.add_argument("--name", required=True)
    init.add_argument("--description", required=True)
    init.add_argument("--out", type=Path, required=True)
    init.add_argument("--requires", action="append", default=[])
    init.add_argument("--conflicts", action="append", default=[])
    add = cmds.add_parser("add", help="Create a local, reproducible candidate ZIP and schema-3 record.")
    add.add_argument("--index", type=Path, default=ROOT / INDEX)
    add.add_argument("--id", required=True)
    add.add_argument("--version", required=True)
    add.add_argument("--source", type=Path, required=True)
    add.add_argument("--out", type=Path, required=True)
    check = cmds.add_parser("check", help="Validate local candidate index, source tree, append-only history and ZIPs.")
    check.add_argument("--index", type=Path, default=ROOT / INDEX)
    check.add_argument("--prior", type=Path)
    check.add_argument("--verify-tree", type=Path)
    check.add_argument("--asset", type=Path, action="append", default=[])
    check.add_argument("--select", action="append", default=[], metavar="ID:VERSION", help="Validate an exact local set of feature versions.")
    for cmd in (add, check):
        cmd.add_argument("--allow-external", action="store_true", help="Allow unresolved ID references for private owner review only.")
    args = parser.parse_args()
    if args.command == "init":
        scaffold(args.out, args.id, args.kind, args.name, args.description, args.requires, args.conflicts)
        print(f"Created local feature scaffold: {args.out}")
        return
    idx, ext = validate_index(read_plain(args.index, MAX_INDEX), args.allow_external)
    if args.command == "add":
        value, tag = slug(args.id), args.version
        version(tag)
        rows = idx["features"].setdefault(value, {})
        require(not rows or version(tag) > version(latest(rows)), "Use a strictly newer local version.")
        row, raw = record(value, tag, args.source)
        rows[tag] = row
        new = encode(idx)
        _, ext = validate_index(new, args.allow_external)
        require(not args.out.is_symlink(), "Use a real output directory.")
        args.out.mkdir(parents=True, exist_ok=True)
        require(is_plain(args.out, directory=True), "Use a real output directory.")
        write_new(args.out / f"{value}-{tag}.zip", raw)
        write_new(args.out / INDEX, new)
        print(f"Staged {value} {tag}; SHA-256 {row['sha256']}")
        print("Local candidate only; the private maintainer must reconcile and rebuild every production pin.")
    else:
        prior = validate_index(read_plain(args.prior, MAX_INDEX), args.allow_external)[0] if args.prior else None
        if prior is not None:
            append_only(prior, idx)
        if args.verify_tree:
            verify_tree(args.verify_tree, idx, prior)
        if args.select:
            verify_selection(idx, args.select)
        for path in args.asset:
            matches = [(r, value, tag) for value, rows in idx["features"].items() for tag, r in rows.items()
                       if path.name == f"{value}-{tag}.zip"]
            require(len(matches) == 1, "No matching local candidate archive pin.")
            verify_archive(path, *matches[0])
            print(f"Verified {path.name}")
        print(f"Checked local index with {len(idx['features'])} feature(s); no submitted code was executed.")
    if ext:
        print("WARNING: external relationships unresolved locally; owner must validate against private catalog.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, UnicodeError, zipfile.BadZipFile, RecursionError) as exc:
        raise SystemExit(str(exc))
