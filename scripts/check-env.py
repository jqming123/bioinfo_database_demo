#!/usr/bin/env python3
"""Report local tool versions, expected files and port availability.

Read-only: installs nothing, opens no database connection and stops no process.
Works on Windows, macOS and Linux with Python 3.10+.
"""
import argparse
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("starter", "solution")
PORTS = (8080, 5173, 4173)


def show_tool(name, arguments):
    executable = shutil.which(name)
    if not executable:
        print(f"[WARN] {name}: not found in PATH")
        return
    try:
        result = subprocess.run(
            [executable, *arguments],
            capture_output=True,
            text=True,
            timeout=20,
        )
        lines = ((result.stdout or "") + (result.stderr or "")).strip().splitlines()
        detail = " | ".join(line.strip() for line in lines[:3]) if lines else f"exit {result.returncode}"
        print(f"[INFO] {name} ({executable}): {detail}")
    except Exception as exc:  # noqa: BLE001 - report and continue
        print(f"[WARN] {name}: version check failed: {exc}")


def port_available(port):
    """Return False if either IPv4 or IPv6 loopback has a listener on the port."""
    for host, family in (("127.0.0.1", socket.AF_INET), ("::1", socket.AF_INET6)):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.3)
                if sock.connect_ex((host, port)) == 0:
                    return False
        except OSError:
            continue
    return True


def edition_root(edition):
    if edition == "package":
        return ROOT if (ROOT / "backend").is_dir() else None
    candidate = ROOT / edition
    if (candidate / "backend").is_dir():
        return candidate
    if (ROOT / "backend").is_dir() and (ROOT / "frontend").is_dir():
        return ROOT
    return None


def check_files(edition):
    root = edition_root(edition)
    if root is None:
        print(f"[WARN] {edition}: backend/frontend not found under {ROOT}")
        return
    backend = root / "backend"
    frontend = root / "frontend"
    wrapper = backend / ("mvnw.cmd" if os.name == "nt" else "mvnw")
    expected = [
        ("Maven wrapper", wrapper),
        ("npm lockfile", frontend / "package-lock.json"),
        ("local database config", backend / "config" / "application-local.yml"),
    ]
    for label, path in expected:
        if path.exists():
            print(f"[OK] {edition}: {label} exists: {path.relative_to(ROOT)}")
        else:
            print(f"[WARN] {edition}: {label} missing: {path.relative_to(ROOT)}")
    if os.name != "nt" and wrapper.exists() and not os.access(wrapper, os.X_OK):
        print(f"[WARN] {edition}: mvnw is not executable; start-backend.py will run it with sh")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--edition",
        choices=(*EDITIONS, "all"),
        default="all",
        help="which edition to inspect (default: all)",
    )
    args = parser.parse_args()

    print(f"[INFO] repository root: {ROOT}")
    print(f"[INFO] python: {sys.version.split()[0]} ({sys.executable})")
    show_tool("java", ["-version"])
    show_tool("javac", ["-version"])
    show_tool("node", ["--version"])
    show_tool("npm", ["--version"])
    show_tool("mvn", ["--version"])

    editions = EDITIONS if args.edition == "all" else (args.edition,)
    packaged = (
        not (ROOT / "starter").is_dir()
        and not (ROOT / "solution").is_dir()
        and (ROOT / "backend").is_dir()
    )
    if packaged and args.edition == "all":
        editions = ("package",)
    for edition in editions:
        check_files(edition)

    for port in PORTS:
        if port_available(port):
            print(f"[OK] 127.0.0.1:{port} is available")
        else:
            print(f"[WARN] 127.0.0.1:{port} is occupied or unavailable")
    print("[INFO] No software installed, database accessed, or process stopped.")


if __name__ == "__main__":
    main()
