import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


module = importlib.util.spec_from_file_location('setup', Path(__file__).parents[1] / 'scripts/setup.py')
setup = importlib.util.module_from_spec(module)
module.loader.exec_module(setup)


class SetupTest(unittest.TestCase):
    def test_detects_invalid_toolchain_before_download(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'rust-toolchain.toml'
            path.write_text('[toolchain]\nchannel="stable"\n')
            with patch.object(setup, 'verified_download') as download:
                with self.assertRaisesRegex(ValueError, 'exact stable release'):
                    setup.rust_setup(Path(directory), path)
                download.assert_not_called()

    def test_accepts_matching_cached_checksum(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            digest = hashlib.sha256(b'fixture').hexdigest()
            (cache / digest).write_bytes(b'fixture')
            self.assertEqual(setup.verified_download('https://invalid.example', digest, cache), cache / digest)

    def test_rejects_corrupted_cached_checksum(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory)
            digest = hashlib.sha256(b'fixture').hexdigest()
            (cache / digest).write_bytes(b'different')
            with self.assertRaisesRegex(ValueError, 'wrong checksum'):
                setup.verified_download('https://invalid.example', digest, cache)
