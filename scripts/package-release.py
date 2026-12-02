#!/usr/bin/env python3
"""Package starter code, solution code, and shared course files separately."""
import argparse
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("starter", "solution")
INSTRUCTOR_DOCS = {
    Path("release-checklist.md"),
    Path("validation-record.md"),
}
INSTRUCTOR_LESSONS = {
    Path("lesson-1-data-and-architecture.md"),
    Path("lesson-2-fullstack-code-walkthrough.md"),
    Path("lesson-3-starter-to-solution-workshop.md"),
}
INSTRUCTOR_SCRIPTS = {
    Path("package-release.py"),
}
EXCLUDED_NAMES = {
    ".git",
    ".DS_Store",
    ".m2repo",
    ".npm-cache",
    "__pycache__",
    "application-local.yml",
    "dist",
    "node_modules",
    "raw",
    "target",
}
EXCLUDED_SUFFIXES = {".pptx"}
EXECUTABLE_SUFFIXES = {".py", ".sh"}
EXECUTABLE_NAMES = {"mvnw"}


def iter_files(base, relative=Path("."), skip=()):
    for entry in sorted((base / relative).iterdir()):
        item = relative / entry.name
        if entry.name in EXCLUDED_NAMES or entry.suffix.lower() in EXCLUDED_SUFFIXES or item in skip:
            continue
        if entry.is_dir():
            yield from iter_files(base, item, skip)
        elif entry.is_file():
            yield item


def add_file(archive, source, arcname):
    info = zipfile.ZipInfo.from_file(source, arcname)
    info.compress_type = zipfile.ZIP_DEFLATED
    mode = 0o755 if (source.suffix in EXECUTABLE_SUFFIXES or source.name in EXECUTABLE_NAMES) else 0o644
    info.external_attr = (mode & 0xFFFF) << 16
    info.create_system = 3  # Unix, so the executable bit survives extraction
    with source.open("rb") as handle:
        archive.writestr(info, handle.read())


def build_edition(edition, version, output_dir):
    package_name = "bioinfo_database_demo"
    zip_path = output_dir / f"{package_name}-{edition}-v{version}.zip"
    edition_root = ROOT / edition
    if not (edition_root / "backend").is_dir() or not (edition_root / "frontend").is_dir():
        raise SystemExit(f"{edition_root} does not look like an edition root")

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for relative in iter_files(edition_root):
            add_file(archive, edition_root / relative, f"{package_name}/{edition}/{relative.as_posix()}")
    return zip_path


def build_shared(version, output_dir):
    package_name = "bioinfo_database_demo"
    zip_path = output_dir / f"{package_name}-shared-v{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        add_file(archive, ROOT / "README.md", f"{package_name}/README.md")
        for name in (".gitattributes", ".gitignore", "LICENSE"):
            add_file(archive, ROOT / name, f"{package_name}/{name}")
        skip_by_dir = {
            "docs": INSTRUCTOR_DOCS,
            "lessons": INSTRUCTOR_LESSONS,
            "scripts": INSTRUCTOR_SCRIPTS,
        }
        for directory in ("database", "docs", "lessons", "scripts"):
            skip = skip_by_dir.get(directory, ())
            for relative in iter_files(ROOT / directory, skip=skip):
                add_file(archive, ROOT / directory / relative,
                         f"{package_name}/{directory}/{relative.as_posix()}")
    return zip_path


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True, help="package version, for example 0.2.0")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "release",
        help="directory for the zip files (default: release/)",
    )
    parser.add_argument(
        "--edition",
        choices=(*EDITIONS, "shared", "all"),
        default="all",
        help="which package(s) to build (default: all three)",
    )
    args = parser.parse_args()

    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    built = []
    if args.edition == "all":
        built = [build_edition(edition, args.version, output_dir) for edition in EDITIONS]
        built.append(build_shared(args.version, output_dir))
    elif args.edition == "shared":
        built = [build_shared(args.version, output_dir)]
    else:
        built = [build_edition(args.edition, args.version, output_dir)]

    sums_path = output_dir / f"SHA256SUMS-{args.version}.txt"
    with sums_path.open("w", encoding="utf-8", newline="\n") as handle:
        for path in built:
            handle.write(f"{digest(path)}  {path.name}  bytes={path.stat().st_size}\n")
    for path in built:
        print(f"[OK] {path} ({path.stat().st_size} bytes)")
    print(f"[OK] {sums_path}")
    print("[INFO] Extract all three archives to the same directory for the complete course.")


if __name__ == "__main__":
    main()
