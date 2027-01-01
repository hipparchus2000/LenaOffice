# LenaOffice v1.05 per-user install (no admin) — fallback if the .exe is unsigned/blocked.
# Run from the folder containing payload\ :  powershell -ExecutionPolicy Bypass -File install-lenaoffice.ps1
$ErrorActionPreference='Stop'
$src = Join-Path $PSScriptRoot '..\payload'; $dst = Join-Path $env:LOCALAPPDATA 'LenaOffice'
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "$src\*.html" $dst -Force; Copy-Item "$src\LICENSE","$src\HONEST-LIMITS.md" $dst -Force; Copy-Item "$src\icons" $dst -Recurse -Force
$group = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\LenaOffice'
New-Item -ItemType Directory -Force $group | Out-Null
$sh = New-Object -ComObject WScript.Shell
@{'LenaOffice'='index.html';'LenaWord'='LenaWord.html';'LenaSheet'='sheet.html';'LenaSlides'='slides.html';
   'LenaDraw'='draw.html';'LenaBase'='base.html';'LenaMath'='math.html';'LenaCalc'='calc.html'}.GetEnumerator() | ForEach-Object {
  $lnk = $sh.CreateShortcut((Join-Path $group ($_.Key + '.lnk'))); $lnk.TargetPath = Join-Path $dst $_.Value; $lnk.Save() }
Write-Host "LenaOffice v1.05 installed to $dst — see Start Menu > LenaOffice"
