# TierPOP 🎯

**Make a tier list. Defend your questionable opinions.**

TierPOP is a free desktop ranking app. Drag characters around, build tiers, and export your masterpiece. Very scientific.

[![Build](https://github.com/ThunderZyro/TierPOP/actions/workflows/build-windows.yml/badge.svg?branch=main)](https://github.com/ThunderZyro/TierPOP/actions/workflows/build-windows.yml)
[**⬇ Download TierPOP**](https://github.com/ThunderZyro/TierPOP/releases/latest)

## Automatic updates

TierPOP checks GitHub Releases for new versions. **When moving from v0.8.0, install the v0.9.0 desktop download once manually.** The previous one-file app cannot install this launcher architecture by itself. The new launcher creates a separate `Content` folder on first run. From then on, updates download and verify `TierPOP-Content.zip` only, then replace that folder; the installed `TierPOP.exe` is left untouched. The content update is shared by Windows, Linux, and macOS.

## Pick your POP

- **Minecraft Characters POP** — browse mobs and characters, then build a tier list.
- **Palworld Pals POP** — browse all 288 Pals with artwork loaded as you scroll.
- **Game Characters POP** — a starter collection of familiar game characters.
- **Make your own POP** — import pictures and text, and create your own tiers.

## Inside the app

- **Home page** with compact starter-collection rows, direct project actions, and clear navigation.
- **Editor** with drag-and-drop, multi-select, undo/redo, projects, templates, and PNG export.
- **Animated ranking** — tiles animate into their new spots after a drop.
- **Zoom** — use the size slider or hold Ctrl and scroll your mouse wheel.
- **Design Studio** — an in-app page for themes, colors, fonts, image fitting, corners, and borders, with matching light and dark interface styling.
- **Quick Guide** — built-in instructions for the whole app.
- **Desktop UI** — rebuilt navigation, tighter spacing, restrained colors, and practical collection browsing without oversized decorative cards.

## Downloads

| Your computer | Download |
|---|---|
| Windows 10/11 · 64-bit | [TierPOP.exe](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-Windows-x64.exe) |
| Linux · x86_64 | [TierPOP for Linux](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-Linux-x86_64.tar.gz) |
| macOS · Apple Silicon | [TierPOP for Apple Silicon](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-macOS-AppleSilicon.zip) |
| macOS · Intel | [TierPOP for Intel](https://github.com/ThunderZyro/TierPOP/releases/latest/download/TierPOP-macOS-Intel.zip) |

**Start it:** Windows — double-click the EXE. Linux — extract, then run `chmod +x TierPOP && ./TierPOP`. macOS — move `TierPOP.app` to Applications; on first launch, Control-click and choose Open because the app is not notarized.

## Artwork and internet use

The editor, projects, and ranking tools work offline. Opening the character collections can download thumbnail art from two public fan resources:

- Palworld icons: [PalDB.gg](https://paldb.gg), an unofficial fan database with 288 Pal entries.
- Minecraft mob previews: [mc-api](https://mc-api.bisai.dev), a free public API with cached renders for vanilla mobs.

TierPOP loads these thumbnails in the background and caches them locally. No account or API key is required. The artwork sites are third-party services and are not affiliated with Pocketpair, Mojang, or Microsoft. You can still rank your own images offline.

## Other details

- Projects stay on your computer.
- TierPOP is an independent project and is **not affiliated with TierMaker**.
- Licensed under the [Unlicense](LICENSE).
- [Builds and test results](https://github.com/ThunderZyro/TierPOP/actions/workflows/build-windows.yml).

---

Made for ranking things that absolutely needed ranking.
