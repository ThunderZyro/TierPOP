# TierPOP

TierPOP is an independent Windows desktop tier-list maker. The local v0.4.4 source package includes the editor, tests, icon assets, and a Windows GitHub Actions build workflow.

This project is not affiliated with TierMaker and does not use TierMaker's code, branding, or template library.

## Build status

The Windows workflow is prepared, but the complete source bundle has **not yet been uploaded to this repository**. Do not run the workflow yet; it will stop at source verification until all 18 verified source chunks are present.

When the source is ready, the workflow will verify the archive checksum, install Python dependencies on a hosted Windows runner, run the test suite and GUI smoke test, build `TierPOP.exe` with PyInstaller, then upload the executable as a GitHub Actions artifact.

You do not need C++, Python, Visual Studio, or a compiler installed on your Windows PC. Core TierPOP editing works offline and does not require an account.

## Local source package

The currently verified source archive is available from the ChatGPT conversation as **TierPOP v0.4.4 source ZIP**. The local source suite passed 53 tests. The Windows GUI and EXE still need to be tested on GitHub Actions.

## Current release

- Version: v0.4.4
- Target: Windows 10/11 x64
- Expected output: `TierPOP.exe`
- Build status: not yet produced
