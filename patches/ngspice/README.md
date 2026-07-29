# Patches applied to the nghdl-simulator (ngspice) source tree

Every `*.patch` in this directory is applied with `patch -p1` from the root of
the tree extracted from `nghdl-simulator-source.tar.xz`, by both installers:

* Ubuntu — `install-nghdl.sh`, function `apply_esim_patches`, right after the
  tarball is unpacked into `$HOME/nghdl-simulator`.
* Windows — `windows/build-windows.ps1` in the
  [eSim](https://github.com/VaradhaCodes/eSim) repository, in the MSYS2 chain
  at the same point.

They live here rather than being baked into the tarball so that each change to
the simulator stays a readable diff that a reviewer can check, instead of an
opaque difference inside a binary blob.

Application is idempotent: an already-applied patch is detected with a reverse
dry run and skipped. A patch that neither applies nor is already applied is a
fatal error — silently building an unpatched simulator is how a fixed bug
comes back.

This directory is the canonical copy, because the tarball it patches lives in
this repository. eSim mirrors it at `patches/ngspice/` so that a build from an
eSim checkout applies the same set; keep the two in step.

Do not put patches for any other tree here. Patches against the eSim /
`ngspice_ghdl.py` Python sources are a different tree with different paths;
mixing them would make every patch fail to apply.

## Contents

* `0002-d_cosim-evaluate-co-simulation-at-operating-point.patch` — makes a
  `d_cosim` block report its real outputs at the operating point instead of
  all-zero, so it agrees with an equivalent NgVeri (Verilator) model of the
  same Verilog from t=0. Touches `src/xspice/icm/digital/d_cosim/cfunc.mod`
  and the ivlng bridge (`src/xspice/verilog/vpi.c`, `icarus_shim.h`). See the
  patch header for the measurements, and eSim's
  [`docs/NGVERI_ACCURACY.md`](https://github.com/VaradhaCodes/eSim/blob/merge-upstream/docs/NGVERI_ACCURACY.md).
