#!/bin/sh
# Rebuild ../nghdl-simulator-source.tar.xz (the ngspice-45.2 based NGHDL
# simulator) from scratch:
#
#   pristine ngspice-45.2 release source
#     + the ghdl/Ngveri XSPICE code-model dirs from the old ngspice-35
#       tarball (taken from this repo's master branch)
#     + the port edits applied by apply_edits_to.py
#       (build-system, spinit, outitf.c close_server)
#
# Inputs (fetched automatically if missing):
#   ngspice-45.2.tar.gz  -- official release, see NGSPICE_URL below
#   nghdl35.tar.xz       -- git show origin/master:nghdl-simulator-source.tar.xz
#
# Run from this directory in MSYS2, git-bash, or any POSIX shell with
# python3, tar, xz and curl on PATH. Works on Linux too.
set -e
cd "$(dirname "$0")"

NGSPICE_URL="https://sourceforge.net/projects/ngspice/files/ng-spice-rework/45.2/ngspice-45.2.tar.gz/download"

if [ ! -f ngspice-45.2.tar.gz ]; then
    echo ">> downloading pristine ngspice-45.2 source"
    curl -L -o ngspice-45.2.tar.gz "$NGSPICE_URL"
fi

if [ ! -d nghdl35/nghdl-simulator-source ]; then
    echo ">> extracting the old ngspice-35 tarball from git master"
    git show origin/master:nghdl-simulator-source.tar.xz > nghdl35.tar.xz
    mkdir -p nghdl35
    tar -xJf nghdl35.tar.xz -C nghdl35
fi

rm -rf tarball_stage
mkdir tarball_stage
tar -xzf ngspice-45.2.tar.gz -C tarball_stage
mv tarball_stage/ngspice-45.2 tarball_stage/nghdl-simulator-source

# graft the eSim model dirs (pristine: no stale objects)
cp -r nghdl35/nghdl-simulator-source/src/xspice/icm/ghdl \
      tarball_stage/nghdl-simulator-source/src/xspice/icm/ghdl
cp -r nghdl35/nghdl-simulator-source/src/xspice/icm/Ngveri \
      tarball_stage/nghdl-simulator-source/src/xspice/icm/Ngveri
rm -f tarball_stage/nghdl-simulator-source/src/xspice/icm/Ngveri/verilated.o

# apply the port edits
BASE=tarball_stage/nghdl-simulator-source NGHDL35=nghdl35/nghdl-simulator-source \
    python3 apply_edits_to.py

cd tarball_stage
tar -cJf ../../nghdl-simulator-source.tar.xz nghdl-simulator-source
cd ..
rm -rf tarball_stage
ls -la ../nghdl-simulator-source.tar.xz
echo OK
