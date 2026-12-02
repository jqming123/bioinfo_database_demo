#!/usr/bin/env python3
"""Run Maven for the starter or solution backend on Windows, macOS or Linux."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("starter", "solution")


def resolve_edition(edition):
    candidate = ROOT / edition
    if (candidate / "backend").is_dir():
        return candidate
    # A packaged source tree has backend/ and frontend/ at its root.
    if (ROOT / "backend").is_dir() and (ROOT / "frontend").is_dir():
        return ROOT
    raise SystemExit(f"Cannot find backend for edition {edition!r} under {ROOT}")


def maven_command(backend):
    if os.name == "nt":
        wrapper = backend / "mvnw.cmd"
        if wrapper.exists():
            return [str(wrapper)]
        if shutil.which("mvn"):
            return ["mvn"]
    else:
        wrapper = backend / "mvnw"
        if wrapper.exists():
            if os.access(wrapper, os.X_OK):
                return [str(wrapper)]
            return ["sh", str(wrapper)]
        if shutil.which("mvn"):
            return ["mvn"]
    raise SystemExit(
        "Maven wrapper is missing and mvn is not in PATH. "
        "Install Maven or restore mvnw/mvnw.cmd."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=EDITIONS, required=True)
    parser.add_argument(
        "--action",
        choices=("run", "package"),
        default="run",
        help="run spring-boot:run or build the jar",
    )
    args = parser.parse_args()

    backend = resolve_edition(args.edition) / "backend"
    command = maven_command(backend)
    if args.action == "run":
        command += ["spring-boot:run", "-Dspring-boot.run.profiles=local"]
    else:
        command += ["clean", "package"]

    print(f"[INFO] edition: {args.edition}")
    print(f"[INFO] working directory: {backend}")
    print("[INFO] " + " ".join(command))
    try:
        result = subprocess.run(command, cwd=backend)
    except KeyboardInterrupt:
        sys.exit(130)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
