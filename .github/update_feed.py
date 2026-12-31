"""Derive the existing AZ10 app feed from verified, signed download packages."""
import argparse
import base64
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import tempfile

import downloads as d
from downloads import check

WIN_PLAYER = "player-windows-x64"
WIN_ENCODER = "encoder-windows-x64"
MAC_ENCODER = "encoder-macos-arm64"
PACKAGES = {
    WIN_PLAYER: "AZ10-Player-Windows-x64.msi",
    WIN_ENCODER: "AZ10-Encoder-Windows-x64.msi",
    MAC_ENCODER: "AZ10-Encoder-macOS-arm64.dmg",
}
FEED = "/contents/updates.json"


def number(row):
    """Match the four unsigned 16-bit fields used by the installed apps."""
    check(isinstance(row, dict), "Missing app version")
    version, build = row.get("version"), row.get("build")
    check(isinstance(version, str) and re.fullmatch(r"[0-9]{1,5}(\.[0-9]{1,5}){2}", version)
          and type(build) is int, "Malformed update version")
    parts = (*map(int, version.split(".")), build)
    check(all(0 <= n <= 65535 for n in parts), "Update field outside the supported range")
    return parts


def mac_version(dmg):
    # The app and its bundled command-line encoder have different versions.
    tool = shutil.which("7z") or str(Path(os.environ["ProgramFiles"]) / "7-Zip/7z.exe")
    result = subprocess.run(
        [tool, "x", "-so", "-bd", "-y", "-spd", str(dmg),
         "AZ10 Encoder/AZ10 Encoder.app/Contents/Info.plist"],
        stdout=subprocess.PIPE, timeout=60, check=True)
    check(0 < len(result.stdout) <= 64 * 1024, "Missing or oversized app Info.plist")
    plist = plistlib.loads(result.stdout)
    check(plist["CFBundleIdentifier"] == "com.azimuthengine.AZ10Encoder",
          "Expected the production Mac Encoder")
    build = plist["CFBundleVersion"]
    check(isinstance(build, str) and re.fullmatch("[0-9]{1,5}", build), "Invalid Mac build")
    return {"version": plist["CFBundleShortVersionString"], "build": int(build)}


def windows_version(msi, role, portable=None):
    args = ["pwsh", "-NoProfile", "-NonInteractive", "-File",
            str(Path(__file__).with_name("windows_version.ps1")), "-Role", role, "-Msi", str(msi)]
    if portable:
        args.extend(["-Portable", str(portable)])
    return json.loads(subprocess.check_output(args, timeout=120))


def fingerprint(items):
    # Bind the read-only inspection to the exact releases and files the write job sees.
    rows = [(key, item["tag"], item["asset"]["name"], item["asset"]["digest"])
            for key, item in sorted(items.items())]
    return d.digest(json.dumps(rows).encode())


def validate(items, report):
    check(report["source"] == fingerprint(items), "Downloads changed during inspection. Retry.")
    apps = report["apps"]
    check(set(apps) == PACKAGES.keys(), "Unexpected set of update clients")
    for key, name in PACKAGES.items():
        number(apps[key])
        check(apps[key]["version"] == items[name]["version"], "Version mismatch for " + name)
    check(apps[WIN_ENCODER]["version"] == items[d.PORTABLE]["version"],
          "Windows Encoder MSI and portable ZIP versions disagree")


def inspect(items):
    with tempfile.TemporaryDirectory() as tmp:
        files = {}
        for name in [*PACKAGES.values(), d.PORTABLE]:
            item = items[name]
            path = Path(tmp) / item["asset"]["name"]
            path.write_bytes(d.download(item["asset"], item["tag"]))
            files[name] = path
        apps = {
            WIN_PLAYER: windows_version(files[PACKAGES[WIN_PLAYER]], "Player"),
            WIN_ENCODER: windows_version(files[PACKAGES[WIN_ENCODER]], "Encoder", files[d.PORTABLE]),
            MAC_ENCODER: mac_version(files[PACKAGES[MAC_ENCODER]]),
        }
    report = {"source": fingerprint(items), "apps": apps}
    validate(items, report)
    return report


def read_feed():
    record = d.api(FEED + "?ref=main")
    check(record["type"] == "file" and record["encoding"] == "base64", "Unexpected feed response")
    data = json.loads(base64.b64decode(record["content"]))
    check(type(data.get("schema")) is int and data["schema"] == 1 and
          isinstance(data.get("apps"), dict), "Unexpected update schema")
    return record["sha"], data


def prepare(feed, apps):
    updated = {**feed, "apps": dict(feed["apps"])}
    for key in PACKAGES:
        old, new = feed["apps"][key], apps[key]
        before, after = number(old), number(new)
        check(after >= before, f"Refusing to downgrade {key} from {before} to {after}")
        if after > before:
            updated["apps"][key] = {**old, "version": new["version"], "build": new["build"]}
    return updated


def publish(items, report):
    validate(items, report)
    sha, current = read_feed()
    updated = prepare(current, report["apps"])
    content = (json.dumps(updated, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    check(len(content) <= 65536, "Update feed exceeds the app limit of 64 KiB")
    d.sync(items)
    d.verify_public(items)
    # Do not announce a stale snapshot if a newer release arrived during verification.
    check(fingerprint(d.candidates(d.releases())) == report["source"],
          "A release changed during verification. Retry.")
    if updated == current:
        print("All three update entries are current. No commit needed.")
        return
    # GitHub rejects the write if someone else edited the file in the meantime.
    result = d.api(FEED, "PUT", {
        "message": "Update AZ10 app versions after verifying public downloads",
        "branch": "main", "sha": sha, "content": base64.b64encode(content).decode("ascii"),
    })
    check(read_feed()[1] == updated, "Check the published updates.json")
    print("Published updates.json", result["commit"]["sha"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "publish"))
    args = parser.parse_args()
    items = d.candidates(d.releases())
    d.verify_sources(items)
    if args.action == "inspect":
        os.environ.pop("GH_TOKEN", None)  # The installer readers only need the public files.
        report = inspect(items)
        text = json.dumps(report, separators=(",", ":"))
        print("Verified app versions", text)
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf8") as output:
                output.write("report=" + text + "\n")
    else:
        check(os.environ.get("GITHUB_REPOSITORY") == d.REPO and os.environ.get("GH_TOKEN"),
              "Only the official repository may publish versions")
        publish(items, json.loads(os.environ["VERIFIED_APPS"]))


if __name__ == "__main__":
    main()
