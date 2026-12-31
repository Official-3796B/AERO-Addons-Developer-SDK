"""Create a reproducible public development SDK archive using a strict source allowlist."""
import argparse
import hashlib
from pathlib import Path
import zipfile
import stat

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    ".gitattributes", ".gitignore",
    ".github/ISSUE_TEMPLATE/private-review.yml", ".github/workflows/check.yml",
    "LICENSE", "NOTICE.md", "README.md", "CONTRIBUTING.md",
    "docs/SCHEMA.md", "docs/TUTORIAL.md", "feature-manifest-v3.json",
    "scripts/feature_release.py", "scripts/build_sdk.py", "tests/test_sdk.py",
    "tests/test_rig_localization.py",
    "docs/RIG-CODEGEN.md", "docs/robot-rig.html", "scripts/rig_codegen.py", "tests/test_rig_codegen.py",
    "simulator/rig-localization-example/case.json",
    "simulator/rig-localization-example/feature/README.md",
    "simulator/rig-localization-example/feature/feature.json",
    "simulator/rig-localization-example/feature/files/include/pluslib_extensions/beacon-offset-demo/api.hpp",
    "simulator/rig-localization-example/feature/files/include/pluslib_extensions/beacon-offset-demo/rig_codegen.hpp",
    "simulator/rig-localization-example/odometry-case.json",
    "simulator/rig-example/case.json", "simulator/rig-example/feature/feature.json",
    "simulator/rig-example/feature/README.md",
    "simulator/rig-example/feature/files/include/pluslib_extensions/number-window-demo/api.hpp",
    "simulator/rig-example/feature/files/include/pluslib_extensions/number-window-demo/rig_codegen.hpp",
    "docs/NATIVE-RUNTIME.md", "scripts/native_case.py", "simulator/native-example/case.json", "tests/test_native_case.py",
    "docs/SIMULATION.md", "scripts/simulation_release.py", "tests/test_simulation_release.py",
    "scripts/build_docs.py", "tests/test_docs.py",
    "docs/index.html", "docs/setup.html", "docs/architecture.html",
    "docs/helper.html", "docs/native.html", "docs/simulation.html", "docs/native-runtime.html", "docs/package.html",
    "docs/relationships.html", "docs/testing.html", "docs/feature-docs.html",
    "docs/operations.html", "docs/submit.html", "docs/faq.html",
    "docs/assets/mark.svg", "docs/assets/sdk.css", "docs/assets/sdk.js",
    "simulator/example/descriptor.json", "simulator/example/adapter.wat", "simulator/example/adapter.wasm",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() or out.is_symlink():
        raise SystemExit("Choose a new archive path.")
    with zipfile.ZipFile(out, "x", allowZip64=False) as archive:
        for name in sorted(FILES):
            path = ROOT / name
            if not path.is_file() or path.is_symlink():
                raise SystemExit(f"Missing or linked SDK file: {name}")
            member = zipfile.ZipInfo(f"AERO-Addons-Developer-SDK/{name}", (1980, 1, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(member, path.read_bytes())
    print(f"{out.name}: {hashlib.sha256(out.read_bytes()).hexdigest()}")

if __name__ == "__main__":
    main()
