# TierPOP

TierPOP is an independent Windows desktop tier-list maker. It is not affiliated with TierMaker and does not use TierMaker's code, branding, or template library.

## Build status

The complete v0.4.4 source bundle is stored in this repository as 18 Base64 chunks under `source/chunks/` and `source/fragments/`. The Windows workflow reconstructs the ZIP and verifies its SHA-256 checksum.

The workflow publishes the verified source ZIP as the `TierPOP-Source` artifact before installing dependencies or packaging the app. This means the source can still be downloaded and inspected even if a later test or Windows packaging step fails.

After a successful Windows build, the workflow also publishes:

- `TierPOP-Windows` — contains `TierPOP.exe`

Check the [Actions tab](https://github.com/ThunderZyro/TierPOP/actions) and open the latest successful run to download its artifacts. The workflow compiles the Python sources, runs the unit tests, builds the executable with PyInstaller, and verifies that the EXE exists before upload.

The executable is built on GitHub's hosted Windows runner, so you do not need C++, Python, Visual Studio, or a compiler installed on your PC. TierPOP's core editing features work offline and do not require an account.

## Current version

- Version: v0.4.4
- Target: Windows 10/11 x64
- Executable: `TierPOP.exe`
- Build workflow: [Build TierPOP for Windows](https://github.com/ThunderZyro/TierPOP/actions/workflows/build-windows.yml)

## Development

The source archive contains the editor, tests, icon assets, and build workflow. The workflow is the authoritative check for source integrity, tests, and Windows packaging.
