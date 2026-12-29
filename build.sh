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

# Ensure vendor LFS radio blobs are pulled.
git -C vendor/google/coral lfs pull

# Prepare Motion Sense & 3D Face ID plugins if their prepare scripts are present.
if [[ -f vendor/hecker/floral/motionsense/tools/prepare.py ]]; then
    python3 vendor/hecker/floral/motionsense/tools/prepare.py || true
fi
if [[ -f vendor/hecker/floral/faceid/tools/prepare.py ]]; then
    python3 vendor/hecker/floral/faceid/tools/prepare.py || true
fi

source build/envsetup.sh
lunch "heckeroid_coral-bp2a-${VARIANT}" || lunch "heckeroid_coral-${VARIANT}"
mka bacon
