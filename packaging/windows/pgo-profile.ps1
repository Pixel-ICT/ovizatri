# Step 2 of the Windows PGO build: run the instrumented browser on Mozilla's
# training pages (build/pgo: Speedometer 3 and a set of saved pages), on real
# Windows. The raw profiles are merged on Linux by scripts/pgo-merge.sh.
#
# usage: pgo-profile.ps1 <browser zip> <pgo-kit.tar.gz> <output dir>
# Output: <output dir>\*.profraw and <output dir>\en-US.log
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
param([string]$Zip, [string]$Kit, [string]$Out)
$ErrorActionPreference = 'Stop'

New-Item -ItemType Directory -Force $Out | Out-Null
$Out = (Resolve-Path $Out).Path
$work = Join-Path $env:RUNNER_TEMP 'pgo'
New-Item -ItemType Directory -Force $work | Out-Null
Expand-Archive $Zip "$work\app"
tar -xzf $Kit -C $work
if ($LASTEXITCODE) { throw 'could not unpack the kit' }
$exe = (Get-ChildItem "$work\app" -Recurse -Filter ovizatri.exe | Select-Object -First 1).FullName
if (-not $exe) { throw "no ovizatri.exe in $Zip" }

# mach insists on a MozillaBuild folder but uses nothing from it here.
New-Item -ItemType Directory -Force "$work\mozilla-build" | Out-Null
$env:MOZILLABUILD = "$work\mozilla-build"
$env:NO_ANSI = '1'   # else mach asks for MozillaBuild's version
$env:MOZBUILD_STATE_PATH = "$work\state"
$env:MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE = 'none'
# Makes ovizatri.exe (a small launcher) wait until the browser has closed.
$env:MOZ_AUTOMATION = '1'
$env:MOZ_FETCHES_DIR = $work   # only used after a crash
$env:UPLOAD_PATH = $Out
$env:JARLOG_FILE = "$Out\en-US.log"

Set-Location "$work\kit"
python mach --no-interactive python build/pgo/profileserver.py --binary $exe
$code = $LASTEXITCODE
Get-Content "$Out\profile-run-*.log" -ErrorAction SilentlyContinue | Select-Object -Last 60
if ($code) { throw "profile run failed with code $code" }
Move-Item *.profraw $Out -ErrorAction SilentlyContinue
Get-ChildItem $Out | Format-Table Name, Length
if (-not (Get-Item "$Out\en-US.log" -ErrorAction SilentlyContinue).Length) { throw 'no jar log: the browser did not run' }
