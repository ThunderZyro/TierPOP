from __future__ import annotations

"""Stable executable launcher; TierPOP's Python app code lives in ./Content."""

import ctypes
import os
import runpy
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath

# These imports make PyInstaller bundle the Qt runtime while leaving app code external.
import PySide6.QtCore  # noqa: F401
import PySide6.QtGui  # noqa: F401
import PySide6.QtWidgets  # noqa: F401

REQUIRED_FILES = {
    "main.py",
    "tierpop_core.py",
    "tierpop_features.py",
    "tierpop_redesign.py",
    "updater.py",
}
MAX_SEED_BYTES = 32 * 1024 * 1024


def _show_error(message: str) -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.MessageBoxW(None, message, "TierPOP", 0x10)
            return
        except Exception:
            pass
    print(message, file=sys.stderr)


def _application_root() -> Path:
    if not getattr(sys, "frozen", False):
        return Path(__file__).resolve().parent
    executable = Path(sys.executable).resolve()
    if sys.platform == "darwin" and executable.parent.name == "MacOS":
        return executable.parent.parent / "Resources"
    return executable.parent


def _extract_seed_content(seed_archive: Path, destination: Path) -> None:
    staging = destination.with_name(destination.name + ".installing")
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    total = 0
    try:
        with zipfile.ZipFile(seed_archive, "r") as bundle:
            for info in bundle.infolist():
                if info.is_dir():
                    continue
                path = PurePosixPath(info.filename)
                if (
                    not info.filename
                    or "\\" in info.filename
                    or path.is_absolute()
                    or any(part in {"", ".", ".."} for part in path.parts)
                ):
                    raise RuntimeError("The built-in TierPOP content has an unsafe file path.")
                if info.filename in seen:
                    raise RuntimeError("The built-in TierPOP content has duplicate paths.")
                seen.add(info.filename)
                total += info.file_size
                if total > MAX_SEED_BYTES:
                    raise RuntimeError("The built-in TierPOP content is unexpectedly large.")
                target = staging.joinpath(*path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(info, "r") as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output, length=256 * 1024)
        if not REQUIRED_FILES.issubset(seen):
            raise RuntimeError("The built-in TierPOP content is incomplete.")
        if destination.exists():
            shutil.rmtree(destination)
        os.replace(staging, destination)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise


def main() -> None:
    root = _application_root()
    content = root / "Content"
    if not all((content / name).is_file() for name in REQUIRED_FILES):
        seed_archive = Path(getattr(sys, "_MEIPASS", root)) / "seed-content.zip"
        if not seed_archive.is_file():
            _show_error("TierPOP could not find its Content folder or built-in recovery copy. Reinstall TierPOP from the official download.")
            raise SystemExit(2)
        try:
            _extract_seed_content(seed_archive, content)
        except Exception as exc:
            _show_error(f"TierPOP could not install its initial content: {exc}")
            raise SystemExit(2) from exc

    sys.path.insert(0, str(content))
    main_file = content / "main.py"
    sys.argv[0] = str(main_file)
    runpy.run_path(str(main_file), run_name="__main__")


if __name__ == "__main__":
    main()
