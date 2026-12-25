"""install.sh against a throwaway HOME: no network, no real service manager."""

import json
import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home)
        for name in ("bin/cli.mjs", "scripts/notion-openapi.json"):
            path = self.home / ".local/share/notion-mcp-shared/runtime" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("prebuilt\n")
        secret = self.home / ".secrets/notion-mcp-shared.env"
        secret.parent.mkdir()
        secret.write_text("NOTION_MCP_AUTH_TOKEN=test\n")
        stub = self.home / "stub"
        stub.mkdir()
        # The service manager answers with the status in SERVICE_STATUS.
        for name in ("launchctl", "systemctl"):
            (stub / name).write_text('#!/bin/sh\nexit "${SERVICE_STATUS:-0}"\n')
            (stub / name).chmod(0o755)
        node = os.path.dirname(shutil.which("node"))
        self.env = {"HOME": str(self.home), "PATH": f"{stub}:{node}:/usr/bin:/bin"}

    def install(self, port, **env):
        return subprocess.run(
            ["bash", str(ROOT / "install.sh"), "--port", str(port)],
            env={**self.env, **env}, capture_output=True, text=True,
        )

    def written(self):
        return sorted(
            p.name for p in self.home.rglob("*notion*")
            if p.is_file() and p.parent.name in ("bin", "LaunchAgents", "user")
        )

    def free_port(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            return probe.getsockname()[1]

    def test_busy_port_and_failed_start_leave_nothing_behind(self):
        with socket.socket() as other:
            other.bind(("127.0.0.1", 0))
            other.listen()
            busy = self.install(other.getsockname()[1])
        self.assertEqual(busy.returncode, 2, busy.stderr)
        self.assertIn("is not free", busy.stderr)
        self.assertNotIn("Installed", busy.stdout)
        self.assertEqual(self.written(), [])

        port = self.free_port()
        failed = self.install(port, SERVICE_STATUS="1")
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(self.written(), [], failed.stderr)

        again = self.install(port)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(len(self.written()), 2)

    def test_clients_that_copy_headers_literally_get_no_variables(self):
        for name in ("antigravity", "kimi-code"):
            config = json.loads((ROOT / "clients" / f"{name}.json").read_text())
            headers = config["mcpServers"]["notion"]["headers"]
            self.assertNotIn("${", json.dumps(headers), name)


if __name__ == "__main__":
    unittest.main()
