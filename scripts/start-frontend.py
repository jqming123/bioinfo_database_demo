#!/usr/bin/env python3
"""Run the Vite dev server or preview for the starter or solution frontend."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("starter", "solution")


def resolve_edition(edition):
    candidate = ROOT / edition
    if (candidate / "frontend").is_dir():
        return candidate
    if (ROOT / "frontend").is_dir() and (ROOT / "backend").is_dir():
        return ROOT
    raise SystemExit(f"Cannot find frontend for edition {edition!r} under {ROOT}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=EDITIONS, required=True)
    parser.add_argument("--mode", choices=("dev", "preview"), default="dev")
    args = parser.parse_args()

    frontend = resolve_edition(args.edition) / "frontend"
    if not (frontend / "node_modules").is_dir():
        raise SystemExit(f"{frontend / 'node_modules'} is missing. Run npm ci in {frontend} first.")
    if args.mode == "preview" and not (frontend / "dist").is_dir():
        raise SystemExit(f"{frontend / 'dist'} is missing. Run npm run build in {frontend} first.")

    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("npm is not in PATH. Install Node.js 22 first.")

    command = [str(npm), "run", args.mode]
    print(f"[INFO] edition: {args.edition}")
    print(f"[INFO] working directory: {frontend}")
    print("[INFO] " + " ".join(command))
    try:
        result = subprocess.run(command, cwd=frontend)
    except KeyboardInterrupt:
        sys.exit(130)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
