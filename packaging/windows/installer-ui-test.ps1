# Clicks through the Ovizatri installer like a person would (no /S) and
# saves a screenshot of every page. Used by .github/workflows/windows.yml.
# usage: installer-ui-test.ps1 <setup.exe> <screenshot dir>
#
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.
param([string]$Setup, [string]$OutDir)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms, System.Drawing
New-Item -ItemType Directory $OutDir -Force | Out-Null
$AE = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]

function Shot($rect, $name) {
  $w = [int]$rect.Width; $h = [int]$rect.Height
  if ($w -lt 50 -or $h -lt 50) { return }
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen([int]$rect.X, [int]$rect.Y, 0, 0, $bmp.Size)
  $bmp.Save((Join-Path $OutDir $name))
  $g.Dispose(); $bmp.Dispose()
}

$p = Start-Process $Setup -PassThru
$page = 0
$deadline = (Get-Date).AddMinutes(8)
$clicked = @()
while ((Get-Date) -lt $deadline) {
  Start-Sleep -Seconds 4
  # The download .exe unpacks itself and starts setup.exe from a temp
  # folder, so look for any top-level window titled "Ovizatri Setup".
  $win = $AE::RootElement.FindAll($TS::Children, [System.Windows.Automation.Condition]::TrueCondition) |
    Where-Object { $_.Current.Name -like '*Ovizatri*' -and $_.Current.Name -like '*Setup*' } |
    Select-Object -First 1
  if (-not $win) {
    if ($page -gt 0 -and -not (Get-Process setup -ErrorAction SilentlyContinue)) { break }
    continue
  }
  $buttons = $win.FindAll($TS::Descendants,
    (New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty,
      [System.Windows.Automation.ControlType]::Button)))
  $names = @($buttons | ForEach-Object { $_.Current.Name.Replace('&', '') })
  $target = $null
  foreach ($want in 'Finish', 'Install', 'Upgrade', 'Next >', 'Next') {
    $b = $buttons | Where-Object { $_.Current.Name.Replace('&', '') -eq $want -and $_.Current.IsEnabled } | Select-Object -First 1
    if ($b) { $target = $b; break }
  }
  if (-not $target) { Write-Host "waiting ($($win.Current.Name)): $($names -join ', ')"; continue }  # e.g. the progress page while files are copied
  $page++
  $label = $target.Current.Name.Replace('&', '').Replace(' >', '')
  Write-Host "page $page buttons: $($names -join ', ') -> clicking $label"
  try { $win.SetFocus() } catch { }
  Start-Sleep -Milliseconds 700
  Shot $win.Current.BoundingRectangle ("installer-{0:D2}-{1}.png" -f $page, $label)
  $clicked += $label
  $target.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
  if ($label -eq 'Finish') { break }
}
# Whole screen at the end (Ovizatri opens after Finish).
Start-Sleep -Seconds 20
Shot ([System.Windows.Forms.Screen]::PrimaryScreen.Bounds) 'installer-after-finish-screen.png'
Write-Host "clicked: $($clicked -join ' -> ')"
if ($clicked -notcontains 'Finish') { throw "installer wizard did not reach Finish" }
if (-not (Test-Path "$env:ProgramFiles\Ovizatri\ovizatri.exe")) { throw "ovizatri.exe not installed" }
