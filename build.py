#!/usr/bin/env python3
"""Build LenaOffice Windows installer sources + Linux .deb + apt repo. Local only."""
import hashlib, os, shutil, subprocess, sys, gzip, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = Path.home()/"workspace/lenaoffice-export-20270101/LenaOffice"  # self-contained copies, v1.05 Export As
VERSION = "1.05"; DEBVER = "1.05-1"
APPS = [  # file, id, display name, blurb
 ("LenaWord.html","word","LenaWord","Documents (ODT/DOCX)"),
 ("sheet.html","sheet","LenaSheet","Spreadsheets (ODS/XLSX)"),
 ("slides.html","slides","LenaSlides","Presentations (ODP/PPTX)"),
 ("draw.html","draw","LenaDraw","Drawing (ODG)"),
 ("base.html","base","LenaBase","Database (ODB)"),
 ("math.html","math","LenaMath","Formulae"),
 ("calc.html","calc","LenaCalc","Calculator"),
]

def w(p, text, mode=0o644):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); p.chmod(mode)

def main():
    assert SRC.is_dir(), SRC
    payload = ROOT/"payload"; shutil.rmtree(payload, ignore_errors=True); payload.mkdir(parents=True)
    SRCFILES = {"LenaWord.html":"LenaWord.html","sheet.html":"LenaSheet.html",
      "slides.html":"LenaSlides.html","draw.html":"LenaDraw.html","base.html":"LenaBase.html",
      "math.html":"LenaMath.html","calc.html":"LenaCalc.html"}
    for f,_,_,_ in APPS:
        assert (SRC/SRCFILES[f]).is_file(), f
        shutil.copy2(SRC/SRCFILES[f], payload/f)
    # launcher
    cards = "\n".join(f'<a class="card" href="{f}"><b>{n}</b><span>{b}</span></a>' for f,_,n,b in APPS)
    w(payload/"index.html", f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>LenaOffice v{VERSION}</title>
<style>body{{font-family:system-ui,sans-serif;background:#17132b;color:#f2eefc;margin:0;padding:28px}}
h1{{margin:0 0 4px}}.ver{{color:#f5b942}}p{{color:#c9c2e0}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;max-width:900px}}
.card{{background:#241d45;border:1px solid #453a7a;border-radius:14px;padding:18px;color:inherit;text-decoration:none}}
.card:hover{{border-color:#f5b942}}.card b{{display:block;font-size:20px;margin-bottom:6px}}.card span{{color:#c9c2e0;font-size:14px}}</style></head>
<body><h1>LenaOffice <span class="ver">v{VERSION} beta</span></h1><p><a href="honest-limits.html" style="color:#f5b942">Beta — read the honest limits first</a> (work on copies; Microsoft formats best-effort, native MS Office unverified).</p><p>Pick an app. Everything runs locally in your browser; files stay on this machine unless you save them elsewhere.</p>
<div class="grid">{cards}</div></body></html>\n""")
    # LICENSE + honest limits ship in every package
    for extra in ("LICENSE","HONEST-LIMITS.md"):
        shutil.copy2(ROOT/extra, payload/extra)
    limits = (ROOT/"HONEST-LIMITS.md").read_text()
    import html as _h
    w(payload/"honest-limits.html", "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
      "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>LenaOffice v"+VERSION+" — beta, honest limits</title>"
      "<style>body{font-family:system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;line-height:1.5}pre{white-space:pre-wrap;font:inherit}</style></head>"
      "<body><pre>"+_h.escape(limits)+"</pre><p><a href=\"index.html\">Back to LenaOffice</a></p></body></html>\n")
    # icons: simple SVG per app
    for f,i,n,b in APPS+[("index.html","office","LenaOffice","")]:
        letter = n.replace("Lena","")[0]
        w(payload/"icons"/f"lenaoffice-{i}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#d99a26"/><circle cx="32" cy="32" r="26" fill="none" stroke="#17132b" stroke-width="3"/><text x="32" y="43" font-family="sans-serif" font-size="30" font-weight="bold" text-anchor="middle" fill="#17132b">{letter}</text></svg>\n')

    # ---- Linux .deb ----
    deb = ROOT/"deb-tree"; shutil.rmtree(deb, ignore_errors=True)
    share = deb/"usr/share/lenaoffice"; share.mkdir(parents=True)
    for p in payload.iterdir():
        if p.is_dir(): shutil.copytree(p, share/p.name)
        else: shutil.copy2(p, share/p.name)
    for f,i,n,b in APPS+[("index.html","office","LenaOffice","Office suite launcher")]:
        w(deb/f"usr/bin/lenaoffice-{i}", f'#!/bin/sh\nexec xdg-open /usr/share/lenaoffice/{f} "$@"\n', 0o755)
        w(deb/f"usr/share/applications/lenaoffice-{i}.desktop", f"""[Desktop Entry]
Type=Application
Name={n}
Comment={b}
Exec=lenaoffice-{i}
Icon=/usr/share/lenaoffice/icons/lenaoffice-{i}.svg
Terminal=false
Categories=Office;
Keywords=office;document;lenaoffice;
""")
    # MIME associations for the editors (open-with)
    mime = {"word":"application/vnd.oasis.opendocument.text;application/vnd.openxmlformats-officedocument.wordprocessingml.document;",
            "sheet":"application/vnd.oasis.opendocument.spreadsheet;application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;",
            "slides":"application/vnd.oasis.opendocument.presentation;application/vnd.openxmlformats-officedocument.presentationml.presentation;",
            "draw":"application/vnd.oasis.opendocument.graphics;",
            "base":"application/vnd.oasis.opendocument.database;",
            "math":"application/vnd.oasis.opendocument.formula;"}
    for f,i,n,b in APPS:
        if i in mime:
            p = deb/f"usr/share/applications/lenaoffice-{i}.desktop"
            p.write_text(p.read_text()+f"MimeType={mime[i]}\n")
    w(deb/"usr/share/doc/lenaoffice/copyright", (ROOT/"LICENSE").read_text())
    w(deb/"usr/share/doc/lenaoffice/HONEST-LIMITS.md", (ROOT/"HONEST-LIMITS.md").read_text())
    size_kb = sum(p.stat().st_size for p in deb.rglob('*') if p.is_file())//1024
    w(deb/"DEBIAN/control", f"""Package: lenaoffice
Version: {DEBVER}
Section: office
Priority: optional
Architecture: all
Maintainer: LenaOS Team <hipparchus2000@gmail.com>
Installed-Size: {size_kb}
Depends: xdg-utils
Description: LenaOffice office suite beta (v{VERSION})
 LenaWord, LenaSheet, LenaSlides, LenaDraw, LenaBase, LenaMath and
 LenaCalc as local single-file web apps. They run in your browser,
 work offline, and keep files on your own machine. ODF by default,
 OOXML supported. Installed as an Office group in the app menu.
""")
    w(deb/"DEBIAN/postinst", "#!/bin/sh\nset -e\ncommand -v update-desktop-database >/dev/null && update-desktop-database -q /usr/share/applications || true\nexit 0\n", 0o755)
    w(deb/"DEBIAN/postrm", "#!/bin/sh\nset -e\ncommand -v update-desktop-database >/dev/null && update-desktop-database -q /usr/share/applications || true\nexit 0\n", 0o755)
    for p in deb.rglob('*'):
        p.chmod(0o755 if p.is_dir() or p.parent.name in ('bin','DEBIAN') and p.suffix=='' and p.name!='control' else 0o644)
    deb.chmod(0o755); (deb/"DEBIAN").chmod(0o755)
    dist = ROOT/"dist"; dist.mkdir(exist_ok=True)
    debfile = dist/f"lenaoffice_{DEBVER}_all.deb"
    subprocess.run(["dpkg-deb","--build","--root-owner-group",str(deb),str(debfile)],check=True)

    # ---- apt repository (flat repo, unsigned local / sign before publishing) ----
    repo = ROOT/"apt-repo"; shutil.rmtree(repo, ignore_errors=True); (repo/"pool/main/l/lenaoffice").mkdir(parents=True)
    shutil.copy2(debfile, repo/f"pool/main/l/lenaoffice/{debfile.name}")
    # Packages index generated in pure python (no apt-ftparchive dependency)
    data = debfile.read_bytes()
    ctrl = subprocess.run(["dpkg-deb","-f",str(debfile)],capture_output=True,text=True,check=True).stdout.rstrip()
    entry = (ctrl+f"\nFilename: pool/main/l/lenaoffice/{debfile.name}\nSize: {len(data)}\n"
             f"MD5sum: {hashlib.md5(data).hexdigest()}\nSHA1: {hashlib.sha1(data).hexdigest()}\n"
             f"SHA256: {hashlib.sha256(data).hexdigest()}\n\n")
    for comp in ("main",):
        d = repo/f"dists/stable/{comp}/binary-all"; d.mkdir(parents=True)
        w(d/"Packages", entry)
        with gzip.open(d/"Packages.gz","wt") as g: g.write(entry)
    # Release file with hashes of indexes
    lines = []
    for p in sorted((repo/"dists/stable").rglob("*")):
        if p.is_file() and p.name != "Release":
            rel = p.relative_to(repo/"dists/stable"); b = p.read_bytes()
            lines.append((hashlib.md5(b).hexdigest(), hashlib.sha1(b).hexdigest(), hashlib.sha256(b).hexdigest(), len(b), str(rel)))
    rel = ("Origin: LenaOS\nLabel: LenaOffice\nSuite: stable\nCodename: stable\nArchitectures: all\nComponents: main\n"
           f"Date: {time.strftime('%a, %d %b %Y %H:%M:%S UTC', time.gmtime())}\nDescription: LenaOffice apt repository\n")
    for name, idx in (("MD5Sum",0),("SHA1",1),("SHA256",2)):
        rel += name+":\n" + "".join(f" {l[idx]} {l[3]:>16} {l[4]}\n" for l in lines)
    w(repo/"dists/stable/Release", rel)
    w(repo/"lenaoffice.list", "# LenaOffice apt source — replace HOST with where apt-repo/ is published (https).\n"
      "# Unsigned for local testing only; sign Release (gpg) and drop trusted=yes before public use.\n"
      "deb [trusted=yes arch=all] https://HOST/lenaoffice-apt stable main\n")
    w(repo/"README-APT.md", f"""# LenaOffice apt repository

Publish the contents of `apt-repo/` over https (e.g. GitHub Pages), then:

    sudo cp lenaoffice.list /etc/apt/sources.list.d/   # after editing HOST
    sudo apt update && sudo apt install lenaoffice

Local test without publishing:

    echo "deb [trusted=yes arch=all] file://$PWD/apt-repo stable main" | sudo tee /etc/apt/sources.list.d/lenaoffice.list
    sudo apt update && sudo apt install lenaoffice

Before public release: GPG-sign `dists/stable/Release` (InRelease/Release.gpg),
publish the public key, and remove `trusted=yes`. Package: lenaoffice {DEBVER}, arch all.
""")

    # ---- Windows: NSIS script (+ Inno + PowerShell fallbacks) ----
    win = ROOT/"windows"; win.mkdir(exist_ok=True)
    files = "\n".join(f'  File "..\\payload\\{f}"' for f,_,_,_ in APPS)
    shortcuts = "\n".join(f'  CreateShortcut "$SMPROGRAMS\\LenaOffice\\{n}.lnk" "$INSTDIR\\{f}"' for f,_,n,_ in APPS)
    delshort = "\n".join(f'  Delete "$SMPROGRAMS\\LenaOffice\\{n}.lnk"' for f,_,n,_ in APPS)
    delfiles = "\n".join(f'  Delete "$INSTDIR\\{f}"' for f,_,_,_ in APPS)
    w(win/"lenaoffice.nsi", f"""; LenaOffice v{VERSION} Windows installer — Start Menu group "LenaOffice"
Unicode True
Name "LenaOffice"
OutFile "..\\dist\\LenaOffice-{VERSION}-Setup.exe"
InstallDir "$PROGRAMFILES64\\LenaOffice"
InstallDirRegKey HKLM "Software\\LenaOffice" "InstallDir"
RequestExecutionLevel admin
VIProductVersion "1.0.2.0"
VIAddVersionKey "ProductName" "LenaOffice"
VIAddVersionKey "FileVersion" "{VERSION}"
VIAddVersionKey "CompanyName" "LenaOS Team"
VIAddVersionKey "FileDescription" "LenaOffice v{VERSION} beta installer"
VIAddVersionKey "LegalCopyright" "Copyright (c) 2026-2027 LenaOS Team, MIT licence"
LicenseData "..\\LICENSE"
Page license
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section "LenaOffice (required)" SecMain
  SectionIn RO
  SetOutPath "$INSTDIR"
{files}
  File "..\\payload\\index.html"
  File "..\\payload\\honest-limits.html"
  File "..\\payload\\HONEST-LIMITS.md"
  File "..\\LICENSE"
  SetOutPath "$INSTDIR\\icons"
  File "..\\payload\\icons\\*.svg"
  WriteUninstaller "$INSTDIR\\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\\LenaOffice"
  CreateShortcut "$SMPROGRAMS\\LenaOffice\\LenaOffice.lnk" "$INSTDIR\\index.html"
{shortcuts}
  CreateShortcut "$SMPROGRAMS\\LenaOffice\\Honest limits (beta).lnk" "$INSTDIR\\honest-limits.html"
  CreateShortcut "$SMPROGRAMS\\LenaOffice\\Uninstall LenaOffice.lnk" "$INSTDIR\\Uninstall.exe"
  WriteRegStr HKLM "Software\\LenaOffice" "InstallDir" "$INSTDIR"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LenaOffice" "DisplayName" "LenaOffice v{VERSION}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LenaOffice" "UninstallString" "$INSTDIR\\Uninstall.exe"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LenaOffice" "DisplayVersion" "{VERSION}"
  WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LenaOffice" "NoModify" 1
  WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LenaOffice" "NoRepair" 1
SectionEnd
Section "Desktop shortcut" SecDesktop
  CreateShortcut "$DESKTOP\\LenaOffice.lnk" "$INSTDIR\\index.html"
SectionEnd
Section "Uninstall"
{delshort}
  Delete "$SMPROGRAMS\\LenaOffice\\LenaOffice.lnk"
  Delete "$SMPROGRAMS\\LenaOffice\\Uninstall LenaOffice.lnk"
  RMDir "$SMPROGRAMS\\LenaOffice"
  Delete "$DESKTOP\\LenaOffice.lnk"
{delfiles}
  Delete "$INSTDIR\\index.html"
  Delete "$INSTDIR\\honest-limits.html"
  Delete "$INSTDIR\\HONEST-LIMITS.md"
  Delete "$INSTDIR\\LICENSE"
  Delete "$SMPROGRAMS\\LenaOffice\\Honest limits (beta).lnk"
  Delete "$INSTDIR\\icons\\*.svg"
  RMDir "$INSTDIR\\icons"
  Delete "$INSTDIR\\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\LenaOffice"
  DeleteRegKey HKLM "Software\\LenaOffice"
SectionEnd
""")
    w(win/"install-lenaoffice.ps1", f"""# LenaOffice v{VERSION} per-user install (no admin) — fallback if the .exe is unsigned/blocked.
# Run from the folder containing payload\\ :  powershell -ExecutionPolicy Bypass -File install-lenaoffice.ps1
$ErrorActionPreference='Stop'
$src = Join-Path $PSScriptRoot '..\\payload'; $dst = Join-Path $env:LOCALAPPDATA 'LenaOffice'
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "$src\\*.html" $dst -Force; Copy-Item "$src\\LICENSE","$src\\HONEST-LIMITS.md" $dst -Force; Copy-Item "$src\\icons" $dst -Recurse -Force
$group = Join-Path $env:APPDATA 'Microsoft\\Windows\\Start Menu\\Programs\\LenaOffice'
New-Item -ItemType Directory -Force $group | Out-Null
$sh = New-Object -ComObject WScript.Shell
@{{'LenaOffice'='index.html';'LenaWord'='LenaWord.html';'LenaSheet'='sheet.html';'LenaSlides'='slides.html';
   'LenaDraw'='draw.html';'LenaBase'='base.html';'LenaMath'='math.html';'LenaCalc'='calc.html'}}.GetEnumerator() | ForEach-Object {{
  $lnk = $sh.CreateShortcut((Join-Path $group ($_.Key + '.lnk'))); $lnk.TargetPath = Join-Path $dst $_.Value; $lnk.Save() }}
Write-Host "LenaOffice v{VERSION} installed to $dst — see Start Menu > LenaOffice"
""")
    # zip payload+ps1 for the fallback route
    zpath = dist/f"LenaOffice-{VERSION}-windows.zip"
    with __import__('zipfile').ZipFile(zpath,'w',__import__('zipfile').ZIP_DEFLATED) as z:
        for p in sorted(payload.rglob('*')):
            if p.is_file(): z.write(p, "payload/"+str(p.relative_to(payload)))
        z.write(win/"install-lenaoffice.ps1","windows/install-lenaoffice.ps1")
        z.write(win/"lenaoffice.nsi","windows/lenaoffice.nsi")
    print("deb", debfile, debfile.stat().st_size)
    print("zip", zpath, zpath.stat().st_size)
    print("payload files", [p.name for p in payload.iterdir()])

if __name__ == "__main__":
    main()
