"""Run from a checkout or against an installed wheel, without external data."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

try:
    from obi_open_mcp import cli, server
except ModuleNotFoundError as exc:
    if exc.name != "obi_open_mcp":
        raise
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from obi_open_mcp import cli, server


class Smoke(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "sample.sqlite"
        con = sqlite3.connect(self.db)
        try:
            con.execute(f"PRAGMA application_id={server.APP_ID}")
            con.execute("CREATE TABLE sources(source_id TEXT,version TEXT,spdx_id TEXT,attribution_text TEXT)")
            con.executemany("INSERT INTO sources VALUES(?,?,?,?)", [(src,"1","CC-BY-4.0",src) for src in server.SRC])
            con.commit()
        finally:
            con.close()
        self.digest = hashlib.sha256(self.db.read_bytes()).hexdigest()

    def invoke(self, *args):
        out = io.StringIO()
        with patch.object(sys, "argv", ["obi-open-mcp", *args]), redirect_stdout(out), redirect_stderr(io.StringIO()):
            cli.main()
        return out.getvalue()

    def test_download_help(self):
        self.assertIn("SHA256SUMS.txt", self.invoke("--download-help"))

    def test_config(self):
        self.assertIn("Cursor", json.loads(self.invoke("--print-client-config")))

    def test_verify_digest(self):
        got = json.loads(self.invoke("--db", str(self.db), "--verify-db", "--verify-sha256", self.digest))
        self.assertEqual(got["database_sha256"], self.digest)
        self.assertEqual(got["quick_check"], "ok")
        with self.assertRaises(SystemExit):
            self.invoke("--db", str(self.db), "--verify-db", "--verify-sha256", "0" * 64)

    def test_session_and_read_only(self):
        svc = server.PublicService(self.db, self.digest)
        self.addCleanup(svc.db.close)
        with self.assertRaises(sqlite3.OperationalError):
            svc.db.execute("CREATE TABLE scratch(x)")
        session = server.Session(svc)
        hello = session.dispatch("initialize", {"protocolVersion":"2025-06-18", "capabilities":{},
                                 "clientInfo":{"name":"unittest","version":"1"}})
        self.assertEqual(hello["protocolVersion"], "2025-06-18")
        session.handle({"jsonrpc":"2.0","method":"notifications/initialized"})
        self.assertEqual(len(session.dispatch("tools/list", {})["tools"]), 10)
        self.assertEqual(len(session.dispatch("resources/list", {})["resources"]), 1)
        envelope = svc.call("sources_and_rights", {})
        self.assertFalse(envelope["platform_status_boundary"]["is_scholarly_consensus"])
