#!/usr/bin/env python3
"""Install the exact Rust toolchain using a checksum-pinned rustup installer."""

import argparse
import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def read_toml(path):
    with path.open("rb") as file:
        return tomllib.load(file)


def verified_download(url, checksum, cache):
    if not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise ValueError(f"Invalid SHA-256 pin for {url}")
    cache.mkdir(parents=True, exist_ok=True)
    destination = cache / checksum
    if not destination.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "vhco-rust-template"})
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            try:
                with urllib.request.urlopen(request, timeout=120) as response:
                    shutil.copyfileobj(response, temporary)
                temporary.flush()
                if hashlib.sha256(temporary_path.read_bytes()).hexdigest() != checksum:
                    raise ValueError(f"Checksum mismatch: {url}")
                temporary.close()
                temporary_path.replace(destination)
            finally:
                temporary_path.unlink(missing_ok=True)
    if hashlib.sha256(destination.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Cached download has the wrong checksum: {destination}")
    return destination


def host_target():
    architecture = {"x86_64": "x86_64", "amd64": "x86_64", "arm64": "aarch64", "aarch64": "aarch64"}
    system = {"Linux": "unknown-linux-gnu", "Darwin": "apple-darwin", "Windows": "pc-windows-msvc"}
    return f"{architecture[platform.machine().lower()]}-{system[platform.system()]}"


def add_path(directory):
    if path_file := os.environ.get("GITHUB_PATH"):
        with open(path_file, "a", encoding="utf-8") as file:
            file.write(f"{directory}\n")


def rust_setup(cache, toolchain_file):
    lock = read_toml(ROOT / "tools/rustup.toml")
    toolchain = read_toml(toolchain_file)["toolchain"]
    channel = toolchain["channel"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", channel):
        raise ValueError("rust-toolchain.toml must select an exact stable release")
    profile = toolchain.get("profile", "minimal")
    components = toolchain.get("components", [])
    if profile not in {"minimal", "default", "complete"}:
        raise ValueError("rust-toolchain.toml must select a valid Rust profile")
    if not isinstance(components, list) or not all(isinstance(component, str) and re.fullmatch(r"[a-z][a-z0-9-]*", component) for component in components):
        raise ValueError("rust-toolchain.toml components must be a list of component names")
    target = host_target()
    suffix = ".exe" if platform.system() == "Windows" else ""
    filename = f"rustup-init{suffix}"
    url = f"https://static.rust-lang.org/rustup/archive/{lock['version']}/{target}/{filename}"
    binary = verified_download(url, lock["sha256"][target], cache)
    cargo_home = Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo"))
    rustup_home = Path(os.environ.get("RUSTUP_HOME", Path.home() / ".rustup"))
    if not cargo_home.is_absolute() or not rustup_home.is_absolute():
        raise ValueError("CARGO_HOME and RUSTUP_HOME must be absolute paths")
    environment = {**os.environ, "CARGO_HOME": str(cargo_home), "RUSTUP_HOME": str(rustup_home)}
    bin_dir = cargo_home / "bin"
    rustup = bin_dir / f"rustup{suffix}"
    with tempfile.TemporaryDirectory() as directory:
        installer = Path(directory) / filename
        shutil.copyfile(binary, installer)
        installer.chmod(0o755)
        subprocess.run([str(installer), "-y", "--no-modify-path", "--default-toolchain", "none"], cwd=directory, env={**environment, "RUSTUP_INIT_SKIP_PATH_CHECK": "yes"}, check=True)
        installed_rustup = subprocess.check_output([str(rustup), "--version"], cwd=directory, text=True, env=environment).split()
    if installed_rustup[1] != lock["version"]:
        raise ValueError("rustup version differs from the lock")
    command = [str(rustup), "toolchain", "install", channel, "--profile", profile, "--no-self-update"]
    for component in components:
        command.extend(["--component", component])
    subprocess.run(command, check=True, env=environment)
    subprocess.run([str(rustup), "default", channel], check=True, env=environment)
    version = subprocess.check_output([str(rustup), "run", channel, "rustc", "--version"], text=True, env=environment).strip()
    if version.split()[1] != channel:
        raise ValueError(f"Unexpected Rust toolchain: {version}")
    print(version)
    add_path(bin_dir)
    if output_file := os.environ.get("GITHUB_OUTPUT"):
        with open(output_file, "a", encoding="utf-8") as file:
            file.write(f"rust-version={channel}\n")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain-file", type=Path, default=Path("rust-toolchain.toml"))
    parser.add_argument("--cache", type=Path, default=Path(os.environ.get("RUNNER_TEMP", ".tools")) / "rustup-downloads")
    args = parser.parse_args()
    try:
        rust_setup(args.cache, args.toolchain_file.resolve())
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Rust setup: {error}\n")
