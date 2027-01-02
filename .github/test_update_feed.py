"""Test feed publication offline. All GitHub requests use local fixtures."""
import base64
import json
import unittest
from unittest.mock import patch

import downloads as d
import update_feed as feed


class UpdateFeed(unittest.TestCase):
    def setUp(self):
        self.current = {"schema": 1, "apps": {
            feed.WIN_PLAYER: {"version": "1.6.1", "build": 0},
            feed.WIN_ENCODER: {"version": "0.2.0", "build": 0},
            feed.MAC_ENCODER: {"version": "0.4.0", "build": 7},
            feed.MAC_PLAYER: {"version": "0.8.1", "build": 10},
            "exporter-windows-x64": {"version": "1.8.0", "build": 0},
            "importer-windows-x64": {"version": "0.2.1", "build": 1},
            "exporter-macos-arm64": {"version": "1.1.0", "build": 3},
            "importer-macos-arm64": {"version": "0.2.0", "build": 3},
            "future-app": {"version": "1.0.0", "build": 2},
        }}
        self.files = {n: n.encode() for n in d.NAMES}
        versions = {n: self.current["apps"][k]["version"] for k, n in feed.PACKAGES.items()}
        versions[d.PORTABLE] = "0.2.0"
        self.origin = {"tag_name": "apps-preview-3", "published_at": "2026-01-01",
                       "id": 1, "draft": False, "assets": []}
        for name, data in self.files.items():
            suffix = "-Windows-" if "-Windows-" in name else "-macOS-"
            original = name.replace(suffix, "-" + versions.get(name, "1.0.0") + suffix)
            self.origin["assets"].append({"name": original, "digest": d.digest(data)})
        for platform in ("Windows-Third-Party-Sources", "Mac-Third-Party"):
            self.origin["assets"].append({"name": "AZ10-" + platform + ".zip", "state": "uploaded"})
        self.items = d.candidates([self.origin])
        self.report = {"source": feed.fingerprint(self.items),
                       "apps": {k: self.current["apps"][k].copy() for k in feed.PACKAGES}}
        self.files["SHA256SUMS"] = d.checksums(self.items)
        self.public = {"draft": False, "body": d.page(self.items),
                       "assets": [{"name": name} for name in self.files]}
        self.checked = set()
        self.writes = []

    def download(self, asset, tag):
        self.assertEqual(tag, d.TAG)
        self.checked.add(asset["name"])
        return self.files[asset["name"]]

    def request(self, path, method="GET", data=None):
        if method == "GET":
            self.assertEqual(path, "/contents/updates.json?ref=main")
            encoded = base64.b64encode(json.dumps(self.current).encode()).decode()
            return {"type": "file", "encoding": "base64", "content": encoded, "sha": "base"}
        self.assertEqual((path, method), ("/contents/updates.json", "PUT"))
        self.assertEqual((data["branch"], data["sha"]), ("main", "base"))
        self.assertEqual(self.checked, d.NAMES | {"SHA256SUMS"})
        self.current = json.loads(base64.b64decode(data["content"]))
        self.writes.append(self.current)
        return {"commit": {"sha": "result"}}

    def publish(self):
        with (patch.object(d, "api", self.request),
              patch.object(d, "releases", return_value=[self.origin]),
              patch.object(d, "sync") as sync,
              patch.object(d, "target", return_value=self.public),
              patch.object(d, "download", self.download),
              patch("builtins.print")):
            feed.publish(self.items, self.report)
            sync.assert_called_once_with(self.items)

    def test_build_only_update_preserves_other_clients_and_retry_is_noop(self):
        self.report["apps"][feed.MAC_ENCODER]["build"] = 8
        previous = self.current
        self.publish()
        self.publish()
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(self.current["apps"][feed.MAC_ENCODER], {"version": "0.4.0", "build": 8})
        for key in previous["apps"].keys() - {feed.MAC_ENCODER}:
            self.assertEqual(self.current["apps"][key], previous["apps"][key])

    def test_new_version_can_restart_build_numbers(self):
        self.current["apps"][feed.MAC_ENCODER] = {"version": "0.3.9", "build": 99}
        self.publish()
        self.assertEqual(self.current["apps"][feed.MAC_ENCODER], {"version": "0.4.0", "build": 7})

    def test_first_entry_of_a_product_is_added(self):
        before = {k: v for k, v in self.current["apps"].items() if k != feed.MAC_PLAYER}
        self.current["apps"] = dict(before)
        self.publish()
        self.assertEqual(self.current["apps"], {**before, feed.MAC_PLAYER: {"version": "0.8.1", "build": 10}})

    def test_every_installer_has_an_update_entry(self):
        self.assertEqual(set(feed.PACKAGES.values()), d.NAMES - {d.PORTABLE})

    def test_no_change_still_verifies_every_download(self):
        self.publish()
        self.assertEqual(self.checked, d.NAMES | {"SHA256SUMS"})
        self.assertFalse(self.writes)

    def test_oversize_feed_is_rejected_before_sync(self):
        self.current["notes"] = "x" * 65536
        with patch.object(d, "sync") as sync, patch.object(d, "api", self.request):
            with self.assertRaisesRegex(RuntimeError, "64 KiB"):
                feed.publish(self.items, self.report)
            sync.assert_not_called()

    def test_corrupt_download_or_stale_checksums_block_commit(self):
        self.report["apps"][feed.WIN_PLAYER]["build"] = 1
        for name in ("SHA256SUMS", d.PORTABLE, "AZ10-Player-macOS-arm64.dmg"):
            original = self.files[name]
            self.files[name] = b"wrong"
            with self.assertRaises(RuntimeError):
                self.publish()
            self.files[name] = original
            self.assertFalse(self.writes)

    def test_concurrent_release_change_blocks_commit(self):
        self.report["apps"][feed.WIN_ENCODER]["build"] = 1
        self.origin["tag_name"] = "apps-preview-4"
        with self.assertRaisesRegex(RuntimeError, "changed during verification"):
            self.publish()
        self.assertFalse(self.writes)

    def test_regression_or_unmatched_metadata_fails_before_mirroring(self):
        with patch.object(d, "sync") as sync, patch.object(d, "api", self.request):
            for version, build in (("0.4.0", 6), ("0.5.0", 1), ("0.4.0", 65536),
                                   ("0.4.0", True), ("0.4.0", -1), ("0.4.0", "7")):
                self.report["apps"][feed.MAC_ENCODER] = {"version": version, "build": build}
                with self.assertRaises(RuntimeError):
                    feed.publish(self.items, self.report)
            sync.assert_not_called()
            self.assertFalse(self.writes)


if __name__ == "__main__":
    unittest.main()
