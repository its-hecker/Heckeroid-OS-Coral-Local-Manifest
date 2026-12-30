#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -eo pipefail

if [[ ! -d .repo ]]; then
    echo "Run this script from the Heckeroid OS Android source root containing .repo." >&2
    exit 1
fi

VARIANT="${HECKEROID_BUILD_VARIANT:-userdebug}"
case "$VARIANT" in
    userdebug|eng|user) ;;
    *) echo "Unsupported build variant: $VARIANT" >&2; exit 1 ;;
esac

manifest_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# Ensure vendor and MindTheGapps LFS blobs are pulled.
git -C vendor/google/coral lfs pull
if [[ -d vendor/gapps ]]; then
    git -C vendor/gapps lfs pull
fi

# Prepare Motion Sense, 3D Face ID, Google Camera, and Heckeroid Suite against the LineageOS 24.0 tree.
python3 "$manifest_dir/tools/prepare.py" --rom-root "$PWD" "$@"

source build/envsetup.sh
lunch "heckeroid_coral-bp2a-${VARIANT}" || lunch "heckeroid_coral-${VARIANT}"

out_product="$(get_build_var PRODUCT_OUT)"
# Remove stale LineageOS/AOSP camera and AudioFX APKs from any earlier build output.
for partition in system system_ext product vendor; do
    for app in Aperture Camera2 AudioFX; do
        if [[ -d "$out_product/$partition/app/$app" || -d "$out_product/$partition/priv-app/$app" ]]; then
            echo "Cleaning stale $app output before building with Google Camera and AudioFX excluded."
            mka installclean
            break 2
        fi
    done
done

mka bacon
