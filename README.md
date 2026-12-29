# Heckeroid OS — Coral Local Manifest (LineageOS 24.0)

Local manifest for **Heckeroid OS** on Google Pixel 4 XL (`coral`), based on **LineageOS 24.0**.

## Repositories Tracked
- **Manifest:** `its-hecker/heckeroid_android` (`lineage-24.0`)
- **Framework / Settings / Vendor Lineage:** `its-hecker/heckeroidos_android_frameworks_base`, `its-hecker/heckeroid_android_packages_apps_Settings`, `its-hecker/heckeroid_android_vendor_lineage` (`lineage-24.0`)
- **Device Tree:** `its-hecker/Heckeroid-Coral-DT` (`lineage-24.0`)
- **Vendor:** `its-hecker/Heckeroid-Coral-Vendor` (`lineage-24.0`, Git LFS)
- **Kernel:** `its-hecker/Heckeroid-Floral-Kernel` (`lineage-24.0`) + `its-hecker/KernelSU-Next` (`cnb_latest_stable`)
- **Heckeroid Suite & Plugins:** `its-hecker/Heckeroid-OS` (`main`), `its-hecker/floral-motionsense-plugin`, `its-hecker/floral-3D-faceid-plugin`

## Sync & Build
```bash
repo init -u https://github.com/its-hecker/heckeroid_android.git -b lineage-24.0 --git-lfs
git clone https://github.com/its-hecker/Heckeroid-OS-Coral-Local-Manifest.git .repo/local_manifests
repo sync -c --no-clone-bundle --no-tags -j$(nproc)
bash .repo/local_manifests/build.sh
```
