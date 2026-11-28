# TierPOP

TierPOP is an independent desktop tier-list maker. It is not affiliated with TierMaker and does not use TierMaker's code, branding, or template library.

## v0.5.1 — Automatic updater

TierPOP now checks the official GitHub release feed every 10 days, downloads the correct package for the current platform, verifies its SHA-256 digest, and offers to restart to install it. Manual checks are available under Help.

## v0.5.0 — Image Library and Design Studio

TierPOP now includes a paginated image catalogue with Minecraft entities and game characters, Google Images search shortcuts, local image importing, and a Design Studio for custom palettes, fonts, image fitting, borders, and rounded corners. Saved projects and templates retain their design settings.

## Downloads

Choose your operating system. These links download the actual app package directly from the latest GitHub Release.

- **Linux (Ubuntu 22.04+ · x86_64):** [Download TierPOP for Linux](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-Linux-x86_64.tar.gz)
- **Windows (10/11 · x64):** [Download TierPOP for Windows](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-Windows-x64.exe)
- **Mac (Apple Silicon · M1/M2/M3/M4):** [Download TierPOP for Apple Silicon](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-macOS-AppleSilicon.zip)
- **Mac (Intel · x86_64):** [Download TierPOP for Intel Mac](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-macOS-Intel.zip)

The links above always point to the latest published desktop release. Clicking one downloads that platform's package; the browser may place it in your Downloads folder or ask where to save it.

## Installing and launching

### Windows 10/11

1. Download `TierPOP-Windows-x64.exe`.
2. Double-click it to launch TierPOP.

### Linux

1. Download and extract `TierPOP-Linux-x86_64.tar.gz`.
2. Open a terminal in the extracted folder.
3. Run:

   ```bash
   chmod +x TierPOP
   ./TierPOP
   ```

### macOS

1. Download the ZIP matching your Mac's processor (Apple Silicon or Intel).
2. Open the ZIP and move `TierPOP.app` to Applications.
3. The app is not notarized with an Apple Developer ID. On first launch, Control-click `TierPOP.app`, choose **Open**, then confirm **Open** if macOS blocks an unidentified developer app.

## Offline and privacy

TierPOP's core tier-list editor runs locally on your computer. It does not require an account, a hosted website, or a remote application server. The source is checked during each build for common network-client imports, and the platform packages are built natively on their target operating systems.

Your operating system may still use its own network services, and downloading updates requires an internet connection.

## Build status

The complete v0.5.1 source bundle is stored in this repository as 23 Base64 chunks under `source/chunks/` and `source/fragments/`. The workflow reconstructs the ZIP and verifies its SHA-256 checksum before building.

GitHub Actions builds and tests four native targets:

- Windows 10/11 x64 (`TierPOP.exe`)
- Linux x86_64 (`TierPOP`)
- macOS Apple Silicon ARM64 (`TierPOP.app`)
- macOS Intel x86_64 (`TierPOP.app`)

All platform builds must pass before the release workflow publishes the direct downloads.

## Development

The source archive contains the editor, tests, icon assets, and build workflow. See the [Build TierPOP workflow](https://github.com/ThunderZyro/TierPOP/actions/workflows/build-windows.yml) for build and test results.
