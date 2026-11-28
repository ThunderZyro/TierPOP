# TierPOP

**TierPOP v0.4.4** is an independent Windows desktop tier-list maker. It supports image ranking, custom tiers, drag-and-drop, reusable local templates, project save/load, undo/redo, and PNG export.

This project is not affiliated with TierMaker and does not use TierMaker's code, branding, or template library.

## Get the Windows EXE

1. Open the **Actions** tab.
2. Select **Build TierPOP for Windows**.
3. Click **Run workflow** (or wait for the automatic build triggered by the source commit).
4. Open the completed run.
5. Download **TierPOP-Windows**, extract it, and run `TierPOP.exe`.

GitHub Actions builds on a hosted Windows runner. You do not need C++, Python, Visual Studio, or a compiler on your PC.

The workflow verifies the source ZIP SHA-256, compiles the Python source, runs 53 source tests, runs an offscreen GUI smoke test, builds the standalone EXE, then runs the frozen smoke-test executable before uploading the EXE.

## Source

The source bundle is stored as Base64 text at [source/TierPOP-v0.4.4-source.zip.b64](./source/TierPOP-v0.4.4-source.zip.b64). The workflow reconstructs and verifies it automatically. The original README and full source are inside the archive.

## Current status

- Release: v0.4.4
- Source tests: 53 passed locally
- Target: Windows 10/11 x64
- Build output: `TierPOP.exe`
- Core editor: offline, no account required

Windows may show SmartScreen because personal builds are not code-signed.
