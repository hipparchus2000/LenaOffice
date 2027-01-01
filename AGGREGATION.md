# LenaOS aggregation — pinned versions

LenaBrowser, LenaOffice and (when created) LenaDesktop are
independent repositories with independent release cadences.
LenaOS aggregates them at build time:

- Pin: LenaOS records exact tag + full commit SHA per component
  in its build manifest (e.g. `components.lock`); never floating
  `main`, never a branch name alone.
- Verify: build checks the checked-out SHA equals the pin and
  fails closed on mismatch; GUID links keep traceability across
  repositories.
- Update: bumping a pin is a deliberate LenaOS commit with the
  component's test evidence (unit/UI/accessibility, version
  stamp) in the commit message; a broken component commit cannot
  break the LenaOS build unnoticed.
- Release: each component tags `vX.Y` releases independently
  (LenaBrowser alpha tags, LenaOffice v1.05+); LenaOS release
  notes list the pinned component versions.
- Kernel, Rattle translation and core services stay in LenaOS:
  proof needs them together. Server stays a branch until it
  ships standalone.
