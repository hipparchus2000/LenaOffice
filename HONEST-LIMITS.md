# LenaOffice v1.01 — beta, honest limits

LenaOffice is a beta. It is free, MIT-licensed, and runs locally in your
browser: your documents stay on your machine unless you save them elsewhere.
There is no charge and no account.

## Read this before trusting it with important documents

- **Work on copies.** Keep your originals and backups. Importing a file
  never changes the original, but before you overwrite an important
  document with a LenaOffice-saved version, open the result and check it
  looks right.
- **Native format is OpenDocument** (.odt, .ods, .odp, .odg, .odb) — an
  open standard LibreOffice and other tools can read. Nothing is locked in.
- **Microsoft formats (.docx, .xlsx, .pptx) are best-effort.** Import and
  export are covered by 191 automated checks (21 shared + 45 Word + 51
  Sheet + 74 Slides, re-run 1 Jan 2027: the format checks pass; 5 checks
  that compare duplicate copies of the apps inside our own repository
  currently fail because the copies have drifted — that does not affect
  these installers, which ship one copy of each editor). **Native
  Microsoft Office has not yet verified these files.** Word, Excel and
  PowerPoint opening them without repair prompts, and how faithful they
  look there, is unproved. Features LenaOffice does not have may be lost
  in conversion.
- **"About 90% of OpenOffice" is an estimate, not a measurement.** It
  comes from a 16 Dec 2026 everyday-functions coverage comparison;
  per-editor estimates ranged roughly 75–92%. There is no single measured
  score, so do not quote "90%" as one.
- **Seven separate editors** (LenaWord, LenaSheet, LenaSlides, LenaDraw,
  LenaBase, LenaMath, LenaCalc), each a single file. There is no combined
  one-app suite.
- **Installers are unsigned.** Windows SmartScreen will warn; the apt
  repository is not yet GPG-signed. Signing is planned before a public
  release is promoted; until then only install copies you obtained from
  the LenaOS Team and check the published SHA256 sums.
- Provided "as is" under the MIT licence, without warranty. That does not
  affect any rights you have under consumer law.

Found a bug? Every editor has a "Report bug" link that opens an email with
the app name and version filled in.

— LenaOS Team, 1 Jan 2027
