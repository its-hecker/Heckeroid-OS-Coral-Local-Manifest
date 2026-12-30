# Heckeroid OS — Coral Local Manifest

Local manifest, plugin preparation tool, and build script for **Heckeroid OS** (LineageOS `lineage-24.0` / Android 17) on the **Google Pixel 4 XL (`coral`)**.

| Field | Value |
| :--- | :--- |
| **Target Device** | Google Pixel 4 XL (`coral`) |
| **Base OS** | LineageOS `lineage-24.0` (Android 17) |
| **Checkout Path** | `.repo/local_manifests` |
| **Maintainer** | [Hecker (`its-hecker`)](https://github.com/its-hecker) |

---

## Contents

| Path | Description |
| :--- | :--- |
| `coral.xml` | Repo local manifest replacing `coral` device, vendor, kernel, and Elmyra projects and adding MindTheGapps 17 (`vendor/gapps`), Heckeroid Suite, plugins, and `KernelSU-Next` |
| `build.sh` | Pulls vendor and MindTheGapps LFS blobs, runs `tools/prepare.py`, cleans stale `Aperture`/`Camera2`/`AudioFX` outputs, runs `lunch`, and starts `mka bacon` |
| `tools/prepare.py` | Validates source inputs, fetches/checks Google Camera and plugin prebuilts, applies guarded framework and suite fixes, and prepares overlays and SELinux policy |
| `tools/google_camera.py` | Downloads and hash-verifies the pinned Google Camera 8.7.250 split APK chunks before building |

---

## Projects Tracked in `coral.xml`

| Repository | Branch | Checkout Path |
| :--- | :--- | :--- |
| [`its-hecker/Heckeroid-Coral-DT`](https://github.com/its-hecker/Heckeroid-Coral-DT) | `lineage-24.0` | `device/google/coral` |
| [`its-hecker/Heckeroid-Coral-Vendor`](https://github.com/its-hecker/Heckeroid-Coral-Vendor) | `lineage-24.0` | `vendor/google/coral` |
| [`its-hecker/Heckeroid-Floral-Kernel`](https://github.com/its-hecker/Heckeroid-Floral-Kernel) | `lineage-24.0` | `kernel/google/msm-4.14` |
| [`its-hecker/KernelSU-Next`](https://github.com/its-hecker/KernelSU-Next) | `cnb_latest_stable` | `kernel/google/msm-4.14/KernelSU-Next` |
| [`its-hecker/Heckeroid-OS`](https://github.com/its-hecker/Heckeroid-OS) | `main` | `vendor/hecker/floral/suite` |
| [`MindTheGapps/vendor_gapps`](https://gitlab.com/MindTheGapps/vendor_gapps) | `cinnamonbun` | `vendor/gapps` |
| [`its-hecker/floral-motionsense-plugin`](https://github.com/its-hecker/floral-motionsense-plugin) | `fix/xda-improvements-20261108` | `vendor/hecker/floral/motionsense` |
| [`its-hecker/floral-3D-faceid-plugin`](https://github.com/its-hecker/floral-3D-faceid-plugin) | `main` | `vendor/hecker/floral/faceid` |
| [`LineageOS/android_packages_apps_ElmyraService`](https://github.com/LineageOS/android_packages_apps_ElmyraService) | `lineage-24.0` | `packages/apps/ElmyraService` |

The top-level manifest ([`its-hecker/heckeroid_android`](https://github.com/its-hecker/heckeroid_android)) separately tracks the `frameworks/base`, `packages/apps/Settings`, and `vendor/lineage` forks.

---

## Prerequisites

- Linux build host configured for LineageOS 24.0 / Android 17 builds
- `repo`, `git`, `git-lfs`, and `python3`

---

## Sync & Build

```bash
mkdir -p ~/heckeroid-coral
cd ~/heckeroid-coral
repo init -u https://github.com/its-hecker/heckeroid_android.git -b lineage-24.0 --git-lfs
git clone https://github.com/its-hecker/Heckeroid-OS-Coral-Local-Manifest.git .repo/local_manifests
repo sync -c --no-clone-bundle --no-tags -j$(nproc)
bash .repo/local_manifests/build.sh
```

### Build Options

- `HECKEROID_BUILD_VARIANT` — defaults to `userdebug` (supported: `userdebug`, `eng`, `user`).
- Extra arguments passed to `build.sh` are forwarded to `tools/prepare.py` (for example, `--offline` to verify cached plugin prebuilts without downloading).

### What `build.sh` Does

1. Verifies it is run from the Android source root containing `.repo`.
2. Runs `git -C vendor/google/coral lfs pull` and `git -C vendor/gapps lfs pull` to ensure radio and MindTheGapps LFS blobs are present.
3. Runs `tools/prepare.py --rom-root "$PWD"` to:
   - Check required device, vendor, framework, plugin, and suite files.
   - Fetch and hash-verify the Google Camera 8.7.250 split APK chunks (`tools/google_camera.py`).
   - Fetch and verify prebuilts for Motion Sense and 3D Face ID.
   - Apply guarded framework fixes (`apply_framework_fixes.py`) and suite preparation (`vendor/hecker/floral/suite/tools/prepare.py`).
   - Collect `config_pluginAllowlist` and `config_biometric_sensors` overlays and generate plugin configurations.
   - Verify readiness for both plugins and the suite.
4. Sources `build/envsetup.sh`, lunches `heckeroid_coral-bp2a-${VARIANT}` (or `heckeroid_coral-${VARIANT}`), cleans stale `Aperture`/`Camera2`/`AudioFX` outputs if present, and runs `mka bacon`.

---

## Troubleshooting

- **Vendor LFS pull fails:** `Heckeroid-Coral-Vendor/.lfsconfig` still references `lfs.undocumented.software`, while the 11 `radio/*` LFS objects are hosted on GitHub LFS (`its-hecker/Heckeroid-Coral-Vendor.git/info/lfs`). Update `.lfsconfig` or override `lfs.url` if the legacy endpoint is unreachable.
- **First build status:** Full Linux/Soong compilation has not yet been verified; see [`Heckeroid-OS`](https://github.com/its-hecker/Heckeroid-OS) for open migration items.

---

## Related Repositories

- [`Heckeroid-OS`](https://github.com/its-hecker/Heckeroid-OS) — Suite app, product config, boot animation, and main documentation
- [`heckeroid_android`](https://github.com/its-hecker/heckeroid_android) — Top-level LineageOS 24.0 manifest
