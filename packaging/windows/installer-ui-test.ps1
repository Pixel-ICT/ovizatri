# Clicks through the Ovizatri installer like a person would (no /S) and
# saves a screenshot of every page. Used by .github/workflows/windows.yml.
# usage: installer-ui-test.ps1 <setup.exe> <screenshot dir>
#
# NSIS wizard buttons are plain Win32 controls on the outer dialog
# (id 1 = Next/Install/Finish, 2 = Cancel, 3 = Back). UI Automation does
# not list them, so we use Win32 calls directly.
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
param([string]$Setup, [string]$OutDir)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class OvzWin {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, EnumProc f, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetDlgItem(IntPtr h, int id);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  public static string Text(IntPtr h) { var s = new StringBuilder(512); GetWindowText(h, s, 512); return s.ToString(); }
  public static IntPtr Find(string a, string b) {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => { if (IsWindowVisible(h)) { var t = Text(h); if (t.Contains(a) && t.Contains(b)) { found = h; return false; } } return true; }, IntPtr.Zero);
    return found;
  }
  public static string AllText(IntPtr p) {
    var sb = new StringBuilder();
    EnumChildWindows(p, (h, l) => { if (IsWindowVisible(h)) sb.Append(Text(h)).Append('|'); return true; }, IntPtr.Zero);
    return sb.ToString();
  }
}
'@
New-Item -ItemType Directory $OutDir -Force | Out-Null

function Shot($x, $y, $w, $h, $name) {
  if ($w -lt 50 -or $h -lt 50) { return }
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($x, $y, 0, 0, $bmp.Size)
  $bmp.Save((Join-Path $OutDir $name))
  $g.Dispose(); $bmp.Dispose()
}

$p = Start-Process $Setup -PassThru
$page = 0
$deadline = (Get-Date).AddMinutes(8)
$clicked = @()
$lastState = ''
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 3
  # The download .exe unpacks itself and starts setup.exe from a temp
  # folder, so look for any top-level window titled "Ovizatri Setup".
  $win = [OvzWin]::Find('Ovizatri', 'Setup')
  if ($win -eq [IntPtr]::Zero) {
    if ($page -gt 0 -and -not (Get-Process setup -ErrorAction SilentlyContinue)) { break }
    continue
  }
  $btn = [OvzWin]::GetDlgItem($win, 1)
  $label = if ($btn -ne [IntPtr]::Zero) { [OvzWin]::Text($btn).Replace('&', '').Replace(' >', '').Trim() } else { '' }
  $state = [OvzWin]::AllText($win)
  $ready = $btn -ne [IntPtr]::Zero -and [OvzWin]::IsWindowVisible($btn) -and [OvzWin]::IsWindowEnabled($btn)
  if (-not $ready -or $state -eq $lastState) { Write-Host "waiting: button '$label' ready=$ready"; continue }  # progress page, or page not changed yet
  $page++
  Write-Host "page ${page}: $state -> clicking $label"
  [OvzWin]::SetForegroundWindow($win) | Out-Null
  Start-Sleep -Milliseconds 800
  $r = New-Object OvzWin+RECT
  [OvzWin]::GetWindowRect($win, [ref]$r) | Out-Null
  Shot $r.L $r.T ($r.R - $r.L) ($r.B - $r.T) ("installer-{0:D2}-{1}.png" -f $page, ($label -replace '[^A-Za-z]', ''))
  $clicked += $label
  $lastState = $state
  [OvzWin]::PostMessage($btn, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero) | Out-Null   # BM_CLICK
  if ($label -eq 'Finish') { break }
  if ($page -gt 12) { break }
}
# Whole screen at the end (Ovizatri opens after Finish).
Start-Sleep -Seconds 20
$sb = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
Shot $sb.X $sb.Y $sb.Width $sb.Height 'installer-after-finish-screen.png'
Write-Host "clicked: $($clicked -join ' -> ')"
if ($clicked -notcontains 'Finish') { throw "installer wizard did not reach Finish" }
if (-not (Test-Path "$env:ProgramFiles\Ovizatri\ovizatri.exe")) { throw "ovizatri.exe not installed" }
