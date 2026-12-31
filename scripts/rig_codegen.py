"""Validate an optional data-only Robot Rig contract inside a pinned C++ package."""
import argparse
import json
from pathlib import Path
import re
import sys

LIMIT = 16 * 1024
BEGIN = b"/*AERO_RIG_CODEGEN_V1\n"
END = b"\n*/\n"
WORDS = set("""alignas alignof and and_eq asm atomic_cancel atomic_commit atomic_noexcept auto bitand bitor bool break case catch char char8_t char16_t char32_t class compl concept const consteval constexpr constinit contract_assert const_cast continue co_await co_return co_yield decltype default delete do double dynamic_cast else enum explicit export extern false final float for friend goto if import inline int long module mutable namespace new noexcept not not_eq nullptr operator or or_eq override private protected public reflexpr register reinterpret_cast requires return short signed sizeof static static_assert static_cast struct switch synchronized template this thread_local throw true try typedef typeid typename union unsigned using virtual void volatile wchar_t while xor xor_eq""".split())

# Must exactly match reserved property policy of the .aero save-file scanner.
RESERVED_SAVE_KEYS = frozenset("""
__proto__ constructor prototype password passphrase token access_token refresh_token
secret credentials api_key module_bytes binary module.wasm sim_plugins
""".split())


def saved_key(value):
    need(isinstance(value, str) and value.lower() not in RESERVED_SAVE_KEYS,
         "Reserved Robot Rig save-file key.")
    return value


def feature_namespace(feature_id):
    saved_key(feature_id)
    return ident(saved_key(feature_id.replace("-", "_")))


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def shape(v, keys):
    need(type(v) is dict and set(v) == set(keys.split()), "Unexpected declaration keys.")


def array(v, limit):
    need(type(v) is list and len(v) <= limit, "Expected bounded list.")
    return v


def ident(v):
    need(type(v) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,47}", v)
         and "__" not in v and v not in WORDS, "Expected portable, unreserved C++ identifier.")
    return v


def unique(pairs):
    d = {}
    for k, v in pairs:
        need(k not in d, "Duplicate JSON key.")
        d[k] = v
    return d


def validate(raw, feature_id, version):
    need(isinstance(raw, bytes) and len(raw) <= LIMIT and raw.startswith(BEGIN) and raw.endswith(END),
         "Expected bounded, exact comment-only rig_codegen.hpp (LF, no BOM).")
    body = raw[len(BEGIN):-len(END)]
    need(not any(bad in body for bad in (b"*/", b"??/", bytes((92, 10)), bytes((92, 13)), bytes((0,)))),
         "Unsafe comment terminator, line splice, trigraph or NUL byte.")
    d = json.loads(body.decode("utf-8"), object_pairs_hook=unique,
                   parse_constant=lambda _: need(False, "Nonfinite JSON number."))
    core = {"schema", "feature_id", "version", "fields", "objects", "initialize"}
    need(type(d) is dict and core <= set(d) <= core | {"requires_config", "localization_methods"},
         "Unexpected Rig declaration keys.")
    need(type(d["schema"]) is int and d["schema"] == 1 and
         d["feature_id"] == feature_id and d["version"] == version, "Rig schema or identity mismatch.")
    need(isinstance(feature_id, str) and len(feature_id) <= 40 and re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", feature_id),
         "Invalid package ID.")
    need(isinstance(version, str) and re.fullmatch(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}", version), "Invalid version.")
    ns = feature_namespace(feature_id)
    fields, objects = set(), set()
    for f in array(d["fields"], 32):
        shape(f, "key label kind default")
        key = ident(saved_key(f["key"]))
        need(key not in fields, "Duplicate field.")
        fields.add(key)
        need(isinstance(f["label"], str) and re.fullmatch(r"[ -~]{1,80}", f["label"]), "Invalid display label.")
        v = f["default"]
        need((f["kind"] == "number" and type(v) in (float, int) and -1e9 <= v <= 1e9)
             or (f["kind"] == "bool" and type(v) is bool), "Invalid field type/default.")

    def args(values):
        for a in array(values, 16):
            shape(a, "field")
            need(ident(a["field"]) in fields, "Unknown argument field.")

    for o in array(d["objects"], 32):
        shape(o, "name type args")
        name = ident(o["name"])
        need(name not in objects, "Duplicate object.")
        objects.add(name)
        need(type(o["type"]) is str, "Invalid object type.")
        parts = o["type"].split("::")
        tail = parts[2:] if parts[:2] == ["lemlib", "addons"] else parts[1:] if parts[:1] == ["pluslib_extensions"] else []
        need(len(parts) <= 12 and len(tail) >= 2 and tail[0] in (ns, "feature_"+ns), "Type outside feature namespace.")
        for part in tail:
            ident(part)
        args(o["args"])
    def calls(items):
        for call in array(items, 32):
            shape(call, "object method args")
            need(ident(call["object"]) in objects, "Unknown initialized object.")
            ident(call["method"])
            args(call["args"])

    calls(d["initialize"])
    required = d.get("requires_config", bool(fields))
    need(type(required) is bool and (required or not fields),
         "requires_config must be Boolean and may not hide declared fields.")
    ids = set()
    for method in array(d.get("localization_methods", []), 8):
        keys = {"id", "label", "mode"}
        need(type(method) is dict and keys <= set(method) <= keys | {"initialize"},
             "Unexpected localization method keys.")
        mid = method["id"]
        need(type(mid) is str and len(mid) <= 80 and mid != "odometry" and
             re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", mid) and
             (mid == feature_id or mid.startswith(feature_id + "-")), "Invalid localization method ID.")
        need(mid not in ids, "Duplicate localization method ID.")
        ids.add(mid)
        need(type(method["label"]) is str and method["label"].strip() and re.fullmatch(r"[ -~]{1,80}", method["label"]),
             "Invalid localization method label.")
        need(method["mode"] in ("wall-reset", "ekf", "mcl", "native-only"),
             "Unknown localization mode; use native-only for an unmodeled estimator.")
        calls(method.get("initialize", []))
    return d


def member(id, kind):
    if kind in ("native-additive", "native"):
        return f"overlay/{id}/include/pluslib/addons/{id}/rig_codegen.hpp"
    if kind == "helper":
        return f"include/pluslib_extensions/{id}/rig_codegen.hpp"
    return None


def verify_members(entries, id, ver, kind):
    path = member(id, kind)
    names = [n for n in entries if n.rsplit("/", 1)[-1].casefold() == "rig_codegen.hpp"]
    need(not names or names == [path], "Rig descriptor must be next to the isolated API header with exact spelling.")
    if names:
        return validate(entries[path], id, ver)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("descriptor", type=Path)
    parser.add_argument("--id", required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    need(not args.descriptor.is_symlink() and args.descriptor.is_file() and args.descriptor.stat().st_size <= LIMIT, "Invalid local descriptor.")
    d = validate(args.descriptor.read_bytes(), args.id, args.version)
    print("Validated Rig v1: %d fields, %d objects, %d unconditional initialization calls, %d localization methods. No contributed code executed." %
          (len(d["fields"]), len(d["objects"]), len(d["initialize"]), len(d.get("localization_methods", []))))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, RecursionError) as exc:
        sys.exit(str(exc))
