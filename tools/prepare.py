#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Prepare Motion Sense, 3D Face ID, and Google Camera against the LineageOS 24.0 Coral tree."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import google_camera


OVERLAY_ROOTS = [
    "vendor/lineage/overlay/common",
    "device/google/coral/overlay",
    "device/google/coral/overlay-lineage",
    "device/google/coral/coral/overlay",
]


def active_arrays(rom, package, array):
    """Return static overlay XMLs defining `array`, ordered from common to device-specific."""
    files = []
    for root in OVERLAY_ROOTS:
        directory = rom / root / package / "res/values"
        if not directory.is_dir():
            continue
        for file in sorted(directory.glob("*.xml")):
            if any(node.get("name") == array for node in ET.parse(file).getroot()):
                files.append(file)
    return files


def run(rom, plugin, tool, *arguments):
    subprocess.run(
        [sys.executable, str(rom / plugin / "tools" / tool), *map(str, arguments)],
        cwd=rom,
        check=True,
    )


def prepare(rom, offline=False, allowlists=(), biometrics=()):
    motion = "vendor/hecker/floral/motionsense"
    face = "vendor/hecker/floral/faceid"
    suite = "vendor/hecker/floral/suite"

    required = [
        "device/google/coral/BoardConfig-common.mk",
        "vendor/google/coral/Android.bp",
        "vendor/gapps/arm64/arm64-vendor.mk",
        "frameworks/base/packages/SystemUI/res/values/config.xml",
        "frameworks/base/core/res/res/values/config.xml",
        f"{motion}/tools/prepare.py",
        f"{face}/tools/prepare.py",
        f"{suite}/suite.mk",
        f"{suite}/prebuilts/google-camera/camera.mk",
    ]
    missing = [rel for rel in required if not (rom / rel).is_file()]
    if missing:
        raise ValueError("Missing source inputs:\n  " + "\n  ".join(missing))

    google_camera.prepare(rom, offline)

    run(rom, face, "apply_framework_fixes.py", "--rom-root", rom, "--check")
    if (rom / suite / "tools/prepare.py").is_file():
        run(rom, suite, "prepare.py", "--rom-root", rom, "--check")

    fetch_args = ["--verify-only"] if offline else []
    for plugin in (motion, face):
        run(rom, plugin, "fetch_prebuilts.py", *fetch_args)
        run(rom, plugin, "check_port.py")

    run(rom, face, "apply_framework_fixes.py", "--rom-root", rom, "--apply")
    if (rom / suite / "tools/prepare.py").is_file():
        run(rom, suite, "prepare.py", "--rom-root", rom, "--apply")

    motion_files = active_arrays(rom, "frameworks/base/packages/SystemUI", "config_pluginAllowlist")
    face_files = active_arrays(rom, "frameworks/base/core/res", "config_biometric_sensors")
    motion_files += [p if p.is_absolute() else rom / p for p in allowlists]
    face_files += [p if p.is_absolute() else rom / p for p in biometrics]

    motion_args = ["--rom-root", rom, "--policy-dir", rom / "device/google/coral/sepolicy"]
    for path in motion_files:
        motion_args += ["--allowlist-xml", path]
    run(rom, motion, "prepare.py", *motion_args)

    face_args = ["--rom-root", rom, "--vendor-tree", rom / "vendor/google/coral"]
    for path in face_files:
        face_args += ["--biometrics-xml", path]
    run(rom, face, "prepare.py", *face_args)

    for plugin in (motion, face):
        run(rom, plugin, "verify_ready.py")

    asset_args = ["--offline"] if offline else []
    run(rom, suite, "prepare_librepods.py", *asset_args)
    run(rom, suite, "fetch_depth_assets.py", *asset_args)
    run(rom, suite, "fetch_theme_assets.py", *asset_args)

    if (rom / suite / "tools/prepare.py").is_file():
        run(rom, suite, "prepare.py", "--rom-root", rom, "--verify")

    print("Heckeroid OS Floral plugin preparation passed.")
    print("Motion allowlist overlays:", *[str(p.relative_to(rom)) for p in motion_files], sep="\n  ")
    print("Face sensor overlays:", *[str(p.relative_to(rom)) for p in face_files], sep="\n  ")
    profile = json.loads((rom / face / "generated/profile.json").read_text())
    print("Hardware biometric sensors:", profile["sensors"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom-root", type=Path, default=Path.cwd())
    parser.add_argument("--offline", action="store_true", help="Use cached, checksum-verified prebuilts")
    parser.add_argument("--allowlist-xml", type=Path, action="append", default=[])
    parser.add_argument("--biometrics-xml", type=Path, action="append", default=[])
    args = parser.parse_args()
    try:
        prepare(args.rom_root.resolve(), args.offline, args.allowlist_xml, args.biometrics_xml)
    except (OSError, ValueError, ET.ParseError, subprocess.CalledProcessError) as error:
        print("Heckeroid Floral setup:", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
