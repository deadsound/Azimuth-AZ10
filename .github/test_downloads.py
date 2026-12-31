"""Offline checks for the public download aliases. No network or credentials needed."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import downloads as d


def release(number, version, names):
    assets = [{"name": n.replace("-Windows-", f"-{version}-Windows-")
               .replace("-macOS-", f"-{version}-macOS-"), "digest": d.digest(n.encode())} for n in names]
    return {"id": number, "tag_name": f"apps-preview-{number}", "draft": False,
            "published_at": "2026-01-01", "assets": assets}


class Downloads(unittest.TestCase):
    def test_partial_release(self):
        previous = release(1, "0.9.0", d.NAMES)
        newest = release(2, "0.10.0", [d.PORTABLE])
        ignored = dict(release(3, "1.0.0", d.NAMES), draft=True)
        selected = d.candidates([ignored, newest, previous])
        self.assertEqual(len(selected), 9)
        self.assertEqual(selected[d.PORTABLE]["version"], "0.10.0")
        self.assertEqual(sum(i["version"] == "0.9.0" for i in selected.values()), 8)
        self.assertEqual(set(line.split()[1] for line in d.checksums(selected).decode().splitlines()), d.NAMES)

    def test_invalid_checksum(self):
        origin = release(1, "1.0.0", d.NAMES)
        origin["assets"].append({"name": "SHA256SUMS"})
        with patch.object(d, "download", return_value=b"wrong"):
            with self.assertRaises(RuntimeError):
                d.verify_sources(d.candidates([origin]))

    def replace(self, fail=None):
        name = d.PORTABLE
        old = {"name": name, "id": 10, "state": "uploaded", "digest": d.digest(b"previous")}
        live = {10: old}
        def current():
            return {"assets": list(live.values()), "body": "title"}
        def api(path, method, data=None, upload=False):
            if upload:
                self.assertEqual(live[10]["name"], name)
                live[11] = {"id": 11, "name": path.split("=")[1], "state": "uploaded",
                            "size": len(data), "digest": d.digest(b"bad" if fail == "upload" else data)}
                return live[11]
            key = int(path.split("/")[-1])
            if method == "DELETE":
                self.assertEqual(live[11]["name"], name)
                del live[key]
            elif method == "PATCH":
                if fail == "switch" and key == 11:
                    raise RuntimeError("Test failure")
                live[key] = dict(live[key], **data)
                return live[key]
            else:
                self.fail(method)
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "api", side_effect=api) as calls:
            path = Path(tmp) / name
            path.write_bytes(b"new")
            with patch.object(d, "target", side_effect=current):
                if fail:
                    with self.assertRaises(RuntimeError):
                        d.mirror(current(), {name: path}, "title")
                    self.assertEqual(live[10], old)
                else:
                    d.mirror(current(), {name: path}, "title")
                    self.assertEqual(live[11]["name"], name)
                    self.assertNotIn(10, live)
                    calls.reset_mock()
                    d.mirror(current(), {name: path}, "title")
                    calls.assert_not_called()

    def test_page_edit_preserves_tag_and_visibility(self):
        for draft in (True, False):
            current = {"assets": [], "body": "old", "draft": draft}
            with patch.object(d, "target", return_value=current), patch.object(d, "api") as api:
                api.return_value = dict(current, body="new", tag_name=d.TAG)
                d.mirror(current, {}, "new")
                api.assert_called_once_with(f"/releases/{d.TARGET}", "PATCH", {
                    "tag_name": "downloads", "body": "new", "draft": draft,
                    "prerelease": True, "make_latest": "false",
                })

    def test_incomplete_upload(self):
        starting = {"name": d.PORTABLE, "id": 10, "state": "starter"}
        ready = {"name": d.PORTABLE, "id": 11, "state": "uploaded", "size": 3,
                 "digest": d.digest(b"new")}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / d.PORTABLE
            path.write_bytes(b"new")
            with patch.object(d, "api", side_effect=[None, ready]) as calls:
                with patch.object(d, "target", return_value={"assets": [ready], "body": "title"}):
                    d.mirror({"assets": [starting]}, {d.PORTABLE: path}, "title")
                self.assertEqual(calls.call_args_list[0].args, ("/releases/assets/10", "DELETE"))

    def test_publish_and_repeat(self):
        self.replace()

    def test_bad_upload_preserves_previous(self):
        self.replace("upload")

    def test_switch_failure_restores_previous(self):
        self.replace("switch")


if __name__ == "__main__":
    unittest.main()
