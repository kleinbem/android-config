"""Unit tests for android-config scripts/gen-known-hosts.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN_SCRIPT = ROOT / "scripts" / "gen-known-hosts.py"


class GenKnownHostsTests(unittest.TestCase):
    def test_generates_sorted_pinned_known_hosts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "infra.yaml"
            out = Path(tmp) / "known_hosts"
            src.write_text(
                "ssh_known_hosts:\n"
                "  beta:\n"
                "    host_names: [beta.home.arpa, 10.0.0.2]\n"
                "    public_key: ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestKeyBeta==\n"
                "  alpha:\n"
                "    host_names: [alpha.home.arpa]\n"
                "    public_key: ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestKeyAlpha=\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(GEN_SCRIPT), str(src), str(out)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            lines = out.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)
            self.assertTrue(lines[0].startswith("alpha.home.arpa ssh-ed25519 "))
            self.assertTrue(lines[1].startswith("beta.home.arpa,10.0.0.2 ssh-ed25519 "))

    def test_rejects_malformed_key_and_injected_hostname(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "known_hosts"
            for label, content in (
                (
                    "bad-key",
                    "ssh_known_hosts:\n  h:\n    host_names: [a.local]\n    public_key: ssh-rsa BAD\n",
                ),
                (
                    "comma-injection",
                    "ssh_known_hosts:\n  h:\n    host_names: ['a.local,*']\n    public_key: ssh-ed25519 AAAA=\n",
                ),
                ("missing-section", "hosts: {}\n"),
            ):
                src = Path(tmp) / f"{label}.yaml"
                src.write_text(content, encoding="utf-8")
                res = subprocess.run(
                    [sys.executable, str(GEN_SCRIPT), str(src), str(out)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(res.returncode, 0, f"{label} should fail")


if __name__ == "__main__":
    unittest.main()
