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
    "docs/SIMULATION.md", "scripts/simulation_release.py", "tests/test_simulation_release.py",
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
