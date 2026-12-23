# requirements/

Infrastructure (see `tests/README.md` for what that means). Split into two
generations that have diverged:

- **`locks/dev-{macos-arm64,ubuntu-x86_64}-py{312,313}.lock`** — the active
  ones. `.github/workflows/ci.yml`'s `locked-install` job regenerates each
  with `pip-compile --extra=dev --generate-hashes` and installs from it with
  `pip install --require-hashes`, so these are what CI (and a reproducible
  dev install) actually depend on. Only ever regenerated for the
  platform/version a workflow run actually built and verified against — check
  individual commit messages; they don't all move together.
- **The eight loose `dev-*.lock` / `runtime-*.lock` files directly under
  `requirements/`** — from this template's initial commit, never regenerated
  since (nothing in CI or any script references them), and now stale relative
  to `locks/` (e.g. an older pinned `python-cad-tools`). Read `locks/` for the
  real, current pins.

**`locks/dev-ubuntu-x86_64-py312.lock` is also the MakeItOurs release lock.**
The hosted pipeline's Build Agent (makeitours-data-plane D105) runs its
`reproducibility` check against exactly this file and fails a release unless
every pin equals the version installed in the released
`makeitours-agentic` sandbox image. The baseline came from the `v0.1.22` image's x86_64 toolchain on
2026-09-26. On 2026-10-07, the lock was regenerated in Linux/amd64 Python 3.12
with `--upgrade-package=python-cad-tools==0.1.17` for the MakeItOurs viewer
branding update; all other package pins were preserved. On 2026-10-08 all four
locks were regenerated the same way with `--upgrade-package=python-cad-tools==0.1.18`
(curved solids pass the IFC bounds check); all other pins were preserved. On 2026-10-19
all four moved to `python-cad-tools==0.1.19` (one-line docstrings for every public helper; same
dependencies) by replacing only its pin and wheel/sdist hashes from PyPI. On 2026-10-21 all four moved to
`python-cad-tools==0.1.20` (shaded renders and `render-ring`; same dependencies) the same way. On 2026-10-27 all four moved to
`python-cad-tools==0.1.21` (validation rejects unapplied placements and stacked solids; same dependencies)
the same way. On 2026-11-02 all four moved to `python-cad-tools==0.1.22` (the canvas-first viewer; same
dependencies) the same way. On 2026-11-03 all four moved to `python-cad-tools==0.1.23` (the camera captures only
what is visible on Hosted and opens prebuilt documents on BYOI; same dependencies) the same way. On 2026-11-03 all four
moved to `python-cad-tools==0.1.24` (plainer capture-sheet wording; same dependencies) the same way. On 2026-11-04 all four
moved to `python-cad-tools==0.1.25` (documents-list file names as written; same dependencies) the same way. On 2026-11-04 all four
moved to `python-cad-tools==0.1.26` (drawing edges drawn solid, not dashed; same dependencies) the same way. On 2026-11-05 all four
moved to `python-cad-tools==0.1.27` (parts coloured only by their material show that colour; same dependencies) the same way. On 2026-11-11 all four
moved to `python-cad-tools==0.1.30` (viewer realistic-image button with a scene picker, plus a
materials inventory and layered wall builder; same dependencies) the same way. On 2026-11-17 all four moved to `python-cad-tools==0.1.32` (the viewer names a board's sides by size, so a joist's thickness is no longer labeled Length (python-cad-tools#11); same
dependencies) the same way. On 2026-11-21 all four moved to `python-cad-tools==0.1.33` (python-cad-tools#13 lengths in feet, #14 loading overlay; same
dependencies) the same way. On 2026-12-01 all four moved to `python-cad-tools==0.1.34` (viewer model snapshots for Hosted
messages, makeitours#294; same dependencies) the same way. On 2026-12-03 all four moved to `python-cad-tools==0.1.35`
(exported bytes parsed once per process, python-cad-tools#21; same dependencies) the same way. On 2026-12-04 all four moved to `python-cad-tools==0.1.36`
(the viewer server holds a browser's burst in its listen queue; same dependencies) the same way. On 2026-12-04 all four moved to `python-cad-tools==0.1.37`
(the Captured view sheet lists what to do first, python-cad-tools#24; same dependencies) the same way. On 2026-12-05 all four moved to `python-cad-tools==0.1.38`
(hash-only verify for prepare-site and per-format build timings, makeitours-data-plane#746; same dependencies) the same way. On 2026-12-05 all four moved to `python-cad-tools==0.1.39`
(viewer compass and floating control pill, makeitours-data-plane#751; same dependencies) the same way. On 2026-12-07 all four moved to `python-cad-tools==0.1.40`
(Properties name tags the element in the app's message and plain accessible names on the capture sheet, python-cad-tools#33 and #32; same dependencies) the same way. On 2026-12-08 all four moved to `python-cad-tools==0.1.41`
(the snapshot step's Add to my message button has an explicit accessible name, python-cad-tools#32; same dependencies) the same way. On 2026-12-09 all four moved to `python-cad-tools==0.1.42`
(the capture sheet's caption box and choice inputs have explicit names, python-cad-tools#32; same dependencies) the same way. Later on 2026-12-09 all four moved to `python-cad-tools==0.1.43`
(the viewer's Properties panel shows only with a selection and closes with ×, python-cad-tools#37; same dependencies) the same way. On 2026-12-10 all four moved to `python-cad-tools==0.1.44`
(download links carry the file's name, python-cad-tools#40; same dependencies) the same way. Later on 2026-12-10 all four moved to `python-cad-tools==0.1.45`
(the viewer skips names while orbiting and panning; same dependencies) the same way. On 2026-12-17 all four moved to `python-cad-tools==0.1.47`
(realistic image rows say where each material is, makeitours#370; same dependencies) the same way. On 2026-12-19 all four moved to `python-cad-tools==0.1.48`
(structured materials with kind classes, makeitours#374; same dependencies) the same way. On 2026-12-21 all four moved to `python-cad-tools==0.1.49`
(the viewer groups build warnings and offers Fix with Sawyer, makeitours#378; same dependencies) the same way. Later on 2026-12-21 all four moved to `python-cad-tools==0.1.50`
(Compare with a photo on the Captured view sheet, makeitours#381; same dependencies) the same way. On 2026-12-22 all four moved to `python-cad-tools==0.1.51`
(the viewer's Reset view and Adjust compass controls have accessible names, python-cad-tools#42; same dependencies) the same way. Later on 2026-12-22 all four moved to `python-cad-tools==0.1.52`
(Fit frames the whole model on portrait phone views, python-cad-tools#39; same dependencies) the same way. On 2026-12-23 all four moved to `python-cad-tools==0.1.53`
(Compare with a photo stays listed in the viewer, greyed out with its reason, makeitours#381; same dependencies) the same way. Later on 2026-12-23 all four moved to `python-cad-tools==0.1.54`
(a compared view names the parts the picture is mostly of, makeitours#388; same dependencies) the same way. The matching sandbox
image must consume this released lock before hosted builds use it. To regenerate:
export the image's versions (`docker run --platform linux/amd64 <image> pip
list --format=freeze`, minus `pip`, `setuptools`, `wheel` and
`makeitours-agentic`), write them into this file as the starting pins, then in
a `python:3.12-slim-bookworm` linux/amd64 container with `pip<26.2` and
pip-tools run
`CUSTOM_COMPILE_COMMAND="pip-compile --extra=dev --generate-hashes --output-file=requirements/locks/dev-ubuntu-x86_64-py312.lock pyproject.toml" pip-compile --extra=dev --generate-hashes --output-file=requirements/locks/dev-ubuntu-x86_64-py312.lock pyproject.toml`
(pip-compile keeps existing pins that satisfy `pyproject.toml`). CI's own
regeneration also keeps these pins, since it starts from the committed file.

If this directory — or the loose top-level files, or `locks/` — is removed or
reorganized, this description no longer applies to whatever replaced it.
