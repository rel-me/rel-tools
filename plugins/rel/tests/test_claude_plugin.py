"""Check what Claude Code will load from the published REL marketplace."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[3]


class ClaudePluginTests(unittest.TestCase):
    def test_marketplace_resolves_browser_skills_and_server(self):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(marketplace["name"], "rel")
        entries = [item for item in marketplace["plugins"] if item["name"] == "rel"]
        self.assertEqual(len(entries), 1)
        plugin = ROOT / entries[0]["source"]
        manifest = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], "rel")
        for skill in ("rel-browser", "crawl-websites-with-rel"):
            path = plugin / manifest["skills"] / skill / "SKILL.md"
            self.assertIn(f"name: {skill}\n", path.read_text())

        # The launcher tests exercise this exact file with isolated app bundles.
        server = plugin / manifest["mcpServers"]
        self.assertTrue(server.samefile(ROOT / "plugins/rel/.mcp.json"))
        self.assertIn("REL", json.loads(server.read_text())["mcpServers"])

    def test_hosts_ship_the_same_plugin_version(self):
        plugin = ROOT / "plugins/rel"
        claude = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(claude["version"], codex["version"])
