"""Derive the AZ10 app feed from verified, signed download packages."""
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
MAC_PLAYER = "player-macos-arm64"
PACKAGES = {
    WIN_PLAYER: "AZ10-Player-Windows-x64.msi",
    WIN_ENCODER: "AZ10-Encoder-Windows-x64.msi",
    MAC_ENCODER: "AZ10-Encoder-macOS-arm64.dmg",
    MAC_PLAYER: "AZ10-Player-macOS-arm64.dmg",
    "exporter-windows-x64": "AZ10-Exporter-Windows-x64.msi",
    "importer-windows-x64": "AZ10-Importer-Windows-x64.msi",
    "exporter-macos-arm64": "AZ10-Exporter-macOS-arm64.dmg",
    "importer-macos-arm64": "AZ10-Importer-macOS-arm64.dmg",
}
# Where each Mac product is inside its disk image, and its bundle identifier.
MAC = {
    "Encoder": ("AZ10 Encoder/AZ10 Encoder.app", "com.azimuthengine.AZ10Encoder"),
    "Player": ("AZ10 Player {version}/Install.app/Contents/Helpers/AZ10 Player.app",
               "com.azimuthdigitalmedia.AZ10Player"),
    "Exporter": ("AZ10 Exporter {version}/Install.app/Contents/PlugIns/ExporterAZ10.bundle",
                 "com.azimuthdigitalmedia.ExporterAZ10"),
    "Importer": ("AZ10 Importer {version}/Install.app/Contents/PlugIns/ImporterAZ10.bundle",
                 "com.azimuthdigitalmedia.ImporterAZ10"),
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


def mac_version(dmg, product, version):
    folder, identifier = MAC[product]
    # The app and its bundled command-line encoder have different versions.
    tool = shutil.which("7z") or str(Path(os.environ["ProgramFiles"]) / "7-Zip/7z.exe")
    result = subprocess.run(
        [tool, "x", "-so", "-bd", "-y", "-spd", str(dmg),
         folder.format(version=version) + "/Contents/Info.plist"],
        stdout=subprocess.PIPE, timeout=60, check=True)
    check(0 < len(result.stdout) <= 64 * 1024, "Missing or oversized app Info.plist")
    plist = plistlib.loads(result.stdout)
    check(plist["CFBundleIdentifier"] == identifier, "Expected the production Mac " + product)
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
        apps = {}
        for key, name in PACKAGES.items():
            product = name.split("-")[1]
            if "-Windows-" in name:
                apps[key] = windows_version(files[name], product,
                                            files[d.PORTABLE] if key == WIN_ENCODER else None)
            else:
                apps[key] = mac_version(files[name], product, items[name]["version"])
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
        old, new = feed["apps"].get(key), apps[key]
        after = number(new)
        if old is None:  # A product's first release with an update notice.
            updated["apps"][key] = {"version": new["version"], "build": new["build"]}
            continue
        before = number(old)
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
        print("Every update entry is current. No commit needed.")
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
