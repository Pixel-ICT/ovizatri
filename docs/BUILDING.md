# Building Ovizatri

## Machine

A full Firefox build needs a strong Linux machine:

| | Minimum (alpha, no PGO/LTO) | Recommended (release) |
| --- | --- | --- |
| CPU | 4 cores (expect 3-5 hours) | 16+ cores (about 1 hour) |
| RAM | 16 GB | 64 GB |
| Disk | 60 GB free | 1-2 TB NVMe |

GitHub's free runners can build the alpha (`.github/workflows/build.yml`).

## Steps (Fedora or Ubuntu)

```sh
# Tools for preparing the source
sudo dnf install git curl gnupg2 patch python3 xz        # Fedora
sudo apt install git curl gnupg patch python3 xz-utils   # Ubuntu

scripts/prepare.sh            # download, verify and patch into work/
scripts/build.sh              # bootstrap toolchain, build, package into dist/
scripts/build.sh --release    # same, with LTO + PGO (build server only)
```

Run the result without installing:

```sh
work/ovizatri-1.0a1/mach run
```

## Packages

```sh
packaging/deb/build-deb.sh 1.0a1 x86_64        # dist/ovizatri_1.0~a1_amd64.deb
# RPM: see the header of packaging/rpm/ovizatri.spec
# Flatpak: packaging/flatpak/com.prithusanyal.Ovizatri.yml
```

## Updating to a new Firefox ESR point release

1. Change `FF_VERSION` and `FF_SHA256` in `upstream.conf` (hash from
   `https://archive.mozilla.org/pub/firefox/releases/<version>esr/SHA256SUMS`).
2. Run `scripts/prepare.sh`. Point releases almost never break the patches.
3. Build, test, tag `vX.Y` and push. CI builds the packages.

## Moving to a new ESR major version (yearly)

```sh
scripts/check-esr-rebase.sh work/ovizatri-* work/librewolf
scripts/rebase-workspace.sh <new-esr-src> work/librewolf /tmp/rebase
# fix the .rej hunks, then:
git -C /tmp/rebase add -A
git -C /tmp/rebase diff --cached HEAD > patches/esr-rebased/librewolf-core-esrNNN.patch
```

Then update `patches/librewolf-keep.txt` (mark patches `as-is` or `rebased`)
and remove the old ESR's rebased patch.
