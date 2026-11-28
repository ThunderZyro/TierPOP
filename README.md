# TierPOP

TierPOP is an independent Windows desktop tier-list maker. It is not affiliated with TierMaker and does not use TierMaker's code, branding, or template library.

## Build status

The complete v0.4.4 source bundle is stored in this repository as 18 Base64 chunks under `source/chunks/` and `source/fragments/`. The Windows workflow reconstructs the ZIP, verifies its SHA-256 checksum, installs dependencies, compiles the Python sources, runs the unit tests, builds `TierPOP.exe` with PyInstaller, and uploads the executable as a GitHub Actions artifact.

**The source bundle is present.** You do not need to upload it again. Check the [Actions tab](https://github.com/ThunderZyro/TierPOP/actions) for the latest Windows build. A successful run publishes two artifacts:

- `TierPOP-Windows` — contains `TierPOP.exe`
- `TierPOP-Source` — contains the verified source ZIP

The executable is built on GitHub's hosted Windows runner, so you do not need C++, Python, Visual Studio, or a compiler installed on your PC. TierPOP's core editing features work offline and do not require an account.

## Current version

- Version: v0.4.4
- Target: Windows 10/11 x64
- Executable: `TierPOP.exe`
- Build workflow: [Build TierPOP for Windows](https://github.com/ThunderZyro/TierPOP/actions/workflows/build-windows.yml)

## Development

The source archive contains the editor, tests, icon assets, and build workflow. The workflow is the authoritative check for source integrity, tests, and Windows packaging.
