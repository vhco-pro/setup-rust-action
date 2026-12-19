#!/usr/bin/env python3
"""Lint workflow YAML with the pinned Linux actionlint binary."""

from pathlib import Path
import subprocess
import tarfile
import tempfile
from setup import ROOT, read_toml, verified_download


lock = read_toml(ROOT / 'tools/actionlint.toml')
version = lock['version']
url = f'https://github.com/rhysd/actionlint/releases/download/v{version}/actionlint_{version}_linux_amd64.tar.gz'
with tempfile.TemporaryDirectory() as directory:
    scratch = Path(directory)
    archive_path = verified_download(url, lock['sha256'], scratch)
    binary = scratch / 'actionlint'
    with tarfile.open(archive_path, 'r:gz') as archive:
        member = archive.getmember('actionlint')
        if not member.isfile():
            raise ValueError('actionlint archive did not contain a regular executable')
        with archive.extractfile(member) as source:
            binary.write_bytes(source.read())
    binary.chmod(0o755)
    subprocess.run([binary], check=True, cwd=ROOT)
