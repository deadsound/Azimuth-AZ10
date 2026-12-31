"""Mirror verified public AZ10 packages under permanent, unversioned names."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import urllib.request

REPO = "deadsound/Azimuth-AZ10"
SITE = "https://github.com/" + REPO
API = "https://api.github.com/repos/" + REPO
UPLOAD = "https://uploads.github.com/repos/" + REPO
TARGET = 505808664
TAG = "downloads"
PAGE = SITE + "/releases/tag/" + TAG
DIRECT = SITE + "/releases/download/" + TAG + "/"
PLATFORMS = {"Windows": "Windows-x64.msi", "Mac": "macOS-arm64.dmg"}
PRODUCTS = {"Encoder": "AZ10 Encoder", "Player": "AZ10 Player",
            "Importer": "Adobe Importer", "Exporter": "Adobe Exporter"}
PORTABLE = "AZ10-Encoder-Windows-x64.zip"
NAMES = {f"AZ10-{p}-{s}" for p in PRODUCTS for s in PLATFORMS.values()} | {PORTABLE}
VERSION = r"(\d+\.\d+\.\d+)"
FILE = re.compile(r"AZ10-(Encoder|Player|Importer|Exporter)-" + VERSION +
                  r"-(Windows-x64\.msi|Windows-x64\.zip|macOS-arm64\.dmg)")
ORIGIN = re.compile(r"apps-(?:preview-\d+|v?\d+\.\d+\.\d+)")
HEADERS = {"User-Agent": "AZ10-downloads"}


def check(test, message):
    if not test:
        raise RuntimeError(message)


def api(path, method="GET", data=None, upload=False):
    headers = dict(HEADERS, Accept="application/vnd.github+json")
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    if upload:
        check(path.startswith(f"/releases/{TARGET}/assets?name="), "Unexpected upload")
        headers["Content-Type"] = {"msi": "application/octet-stream", "dmg": "application/x-apple-diskimage",
                                   "zip": "application/zip"}.get(path.split(".")[-1], "text/plain")
    elif data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    request = urllib.request.Request((UPLOAD if upload else API) + path, data, headers, method=method)
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.loads(response.read() or b"null")


def releases():
    records = []
    for page in range(1, 101):
        rows = api(f"/releases?per_page=100&page={page}")
        records.extend(rows)
        if len(rows) < 100:
            return records
    raise RuntimeError("Review release pagination")


def candidates(records):
    selected = {}
    for rel in records:
        tag = rel["tag_name"]
        if rel["draft"] or not ORIGIN.fullmatch(tag):
            continue
        for asset in rel["assets"]:
            m = FILE.fullmatch(asset["name"])
            if not m:
                continue
            product, version, suffix = m.groups()
            name = f"AZ10-{product}-{suffix}"
            if name not in NAMES:
                continue
            key = (tuple(map(int, version.split("."))), rel["published_at"], rel["id"])
            if name not in selected or key > selected[name]["rank"]:
                selected[name] = dict(rank=key, version=version, tag=tag, asset=asset, release=rel)
    check(set(selected) == NAMES, "Missing packages " + str(NAMES - selected.keys()))
    return dict(sorted(selected.items()))


def download(asset, tag):
    name = asset["name"]
    expected = SITE + "/releases/download/" + tag + "/" + name
    check(asset["browser_download_url"] == expected and asset["state"] == "uploaded", name)
    max_size = (1 if name == "SHA256SUMS" else 512) << 20
    check(0 < asset["size"] <= max_size, name + " size")
    # Public URLs only. Do not send the workflow token on download redirects.
    with urllib.request.urlopen(urllib.request.Request(expected, headers=HEADERS), timeout=150) as r:
        data = r.read(asset["size"] + 1)
    check(len(data) == asset["size"] and asset["digest"] == digest(data), name + " integrity")
    return data


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def verify_sources(items):
    sums = {}
    for name, item in items.items():
        tag = item["tag"]
        if tag not in sums:
            index = {a["name"]: a for a in item["release"]["assets"]}
            lines = download(index["SHA256SUMS"], tag).decode("utf-8-sig").splitlines()
            sums[tag] = set(lines)
        asset = item["asset"]
        value = asset["digest"]
        check(re.fullmatch(r"sha256:[a-f0-9]{64}", value) and
              value[7:] + "  " + asset["name"] in sums[tag], name + " missing from signed-build checksums")


def checksums(items):
    return "".join(f"{i['asset']['digest'][7:]}  {n}\n" for n, i in items.items()).encode()


def table(items, versions=True):
    def link(name, kind):
        version = items[name]["version"] + " · " if versions else ""
        return f"[{version}{kind}]({DIRECT}{name})"
    lines = ["| Application | Windows x64 | Mac · Apple silicon |", "|---|---|---|"]
    for product, title in PRODUCTS.items():
        win = link(f"AZ10-{product}-{PLATFORMS['Windows']}", "Installer")
        if product == "Encoder":
            win += " · " + link(PORTABLE, "Portable ZIP")
        mac = link(f"AZ10-{product}-{PLATFORMS['Mac']}", "Disk image")
        lines.append(f"| **{title}** | {win} | {mac} |")
    return "\n".join(lines)


def page(items):
    sources = []
    for platform, suffix in PLATFORMS.items():
        base = "Windows" if platform == "Windows" else "Mac"
        filename = "AZ10-" + base + "-Third-Party" + ("-Sources" if platform == "Windows" else "") + ".zip"
        grouped = {}
        for name, item in items.items():
            if name.endswith(suffix) or (platform == "Windows" and name == PORTABLE):
                files = item["release"]["assets"]
                check(any(a["name"] == filename and a["state"] == "uploaded" for a in files),
                      f"Missing {filename} in {item['tag']}")
                label = name.split("-")[1]
                if label not in grouped.setdefault(item["tag"], []):
                    grouped[item["tag"]].append(label)
        for tag, labels in grouped.items():
            sources.append(f"- [{platform} · {', '.join(labels)}]({SITE}/releases/download/{tag}/{filename})")
    return f"""Choose your application and platform. Bookmark [this page]({PAGE}) for the current public previews.

{table(items)}

**Encoder** converts video and PNG sequences. **Player** plays your files. In Adobe apps, use **Importer** to open AZ10 files and **Exporter** to render them.

Windows Player requires Vulkan. On Apple silicon, Encoder requires macOS 15 or later. Player and Adobe plug-ins require macOS 27 or later. The plug-ins target Adobe 2027.

[Encoder setup]({SITE}/blob/main/docs/Encoder.md) · [Player and Adobe setup]({SITE}/blob/main/docs/Applications.md) · [Checksums]({DIRECT}SHA256SUMS) · [Release history]({SITE}/blob/main/docs/Releases.md)

### Third-party sources and licenses

These free, closed-source apps use FFmpeg shared libraries. The following archives contain the corresponding third-party sources, notices and build instructions.

""" + "\n".join(sources)


def target():
    rel = api(f"/releases/{TARGET}")
    check(rel["id"] == TARGET and rel["tag_name"] == TAG and rel["prerelease"] and
          not rel.get("immutable"), "Unexpected downloads release")
    return rel


def mirror(rel, files, body):
    # All source files and checksums have been verified before any changes.
    current = {a["name"]: a for a in rel["assets"]}
    def rename(asset, name):
        updated = api(f"/releases/assets/{asset['id']}", "PATCH", {"name": name})
        check(updated["name"] == name and updated["digest"] == asset["digest"], "Rename mismatch")
        return updated

    for name, path in files.items():
        check(name in NAMES | {"SHA256SUMS"}, "Unexpected asset")
        data = path.read_bytes()
        wanted = digest(data)
        old = current.get(name)
        # A dropped GitHub connection may leave an empty "starter" record.
        if old and old["state"] == "starter":
            api(f"/releases/assets/{old['id']}", "DELETE")
            current.pop(name)
            old = None
        backups = [a for n, a in current.items() if
                   n == f"previous-{a['id']}-{name}" and a["state"] == "uploaded"]
        if not old and backups:
            check(len(backups) == 1, "Review unfinished switch for " + name)
            old = rename(backups[0], name)
        if old and old["digest"] == wanted:
            continue
        # Keep the last good copy available during upload. Switch names only
        # after GitHub confirms the new digest. Never touch a numbered release.
        pending = f"pending-{wanted[7:23]}-{name}" if old else name
        new = current.get(pending)
        if new and new["state"] == "starter":
            api(f"/releases/assets/{new['id']}", "DELETE")
            new = None
        if not new:
            new = api(f"/releases/{TARGET}/assets?name={pending}", "POST", data, upload=True)
        check(new["state"] == "uploaded" and new["digest"] == wanted and new["size"] == len(data), name)
        if old:
            saved = rename(old, f"previous-{old['id']}-{name}")
            try:
                rename(new, name)
            except Exception:
                if not any(a["name"] == name for a in target()["assets"]):
                    rename(saved, name)
                raise
            api(f"/releases/assets/{saved['id']}", "DELETE")
        print("Verified", name, flush=True)
    fresh = target()
    approved = {n: digest(p.read_bytes()) for n, p in files.items()}
    check({a["name"]: a["digest"] for a in fresh["assets"] if a["name"] in approved and a["state"] == "uploaded"} == approved,
          "Current asset verification failed")
    if fresh["body"].replace("\r", "").strip() != body.strip():
        # Editing a draft without tag_name can unset its reserved tag.
        updated = api(f"/releases/{TARGET}", "PATCH", {
            "tag_name": TAG, "body": body, "draft": fresh["draft"],
            "prerelease": True, "make_latest": "false",
        })
        check(updated["tag_name"] == TAG and updated["draft"] == fresh["draft"] and
              updated["body"].replace("\r", "").strip() == body.strip(),
              "Unexpected download page update")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync", action="store_true", help="Refresh the fixed download assets")
    parser.add_argument("--check", action="store_true", help="Download and verify all public links")
    parser.add_argument("--links", type=Path, help="Write the current website link mapping")
    args = parser.parse_args()
    items = candidates(releases())
    verify_sources(items)
    sums = checksums(items)
    body = page(items)
    print(body, flush=True)
    if args.links:
        with args.links.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Download", "Versioned URL", "Permanent URL"])
            for name, item in items.items():
                writer.writerow([name, item["asset"]["browser_download_url"], DIRECT + name])
    if args.sync:
        event_tag = os.environ.get("RELEASE_TAG")
        if event_tag:
            check(ORIGIN.fullmatch(event_tag) and any(i["tag"] == event_tag for i in items.values()),
                  "This release has no matching current AZ10 packages. Check tag and filenames.")
        check(os.environ.get("GITHUB_REPOSITORY") == REPO and os.environ.get("GH_TOKEN"),
              "Run the downloads workflow in the official repo")
        rel = target()
        existing = {a["name"]: a["digest"] for a in rel["assets"] if a["state"] == "uploaded"}
        with tempfile.TemporaryDirectory() as folder:
            changed = {}
            for name, item in items.items():
                if existing.get(name) == item["asset"]["digest"]:
                    continue
                path = Path(folder) / name
                path.write_bytes(download(item["asset"], item["tag"]))
                changed[name] = path
            path = Path(folder) / "SHA256SUMS"
            path.write_bytes(sums)
            changed[path.name] = path
            mirror(rel, changed, body)
        final = target()
        expected = {n: (i["asset"]["digest"], i["asset"]["size"]) for n, i in items.items()}
        expected["SHA256SUMS"] = (digest(sums), len(sums))
        ready = {a["name"]: (a["digest"], a["size"]) for a in final["assets"]
                 if a["state"] == "uploaded" and a["name"] in expected}
        check(ready == expected, "Incomplete downloads release")
        # An interrupted run may have switched filenames but missed cleanup.
        for asset in final["assets"]:
            for name in expected:
                previous = f"previous-{asset['id']}-{name}"
                if asset["name"] == previous:
                    api(f"/releases/assets/{asset['id']}", "DELETE")
        print("All nine installers and archives plus SHA256SUMS verified")
    if args.check:
        rel = target()
        assets = {a["name"]: a for a in rel["assets"]}
        check(not rel["draft"] and rel["body"].replace("\r", "").strip() == body.strip(), "Stale page")
        check(download(assets["SHA256SUMS"], TAG) == sums, "Stale checksums")
        for name, item in items.items():
            check(digest(download(assets[name], TAG)) == item["asset"]["digest"], name)
            print("Public download verified", name, flush=True)


if __name__ == "__main__":
    main()
