# Slim Windows one-file build for TierPOP.
#
# Keep the Qt Core/Gui/Widgets runtime and the Windows platform plugin.
# TierPOP does not use Qt Network (the updater uses Python urllib), QML/Quick,
# PDF, SVG, OpenGL, virtual keyboard, or Qt's translation catalogues.

from pathlib import Path

root = Path.cwd()

excluded_modules = [
    "PySide6.Qt3DAnimation", "PySide6.Qt3DCore", "PySide6.Qt3DExtras",
    "PySide6.Qt3DInput", "PySide6.Qt3DLogic", "PySide6.Qt3DQuick",
    "PySide6.Qt3DRender", "PySide6.QtBluetooth", "PySide6.QtCharts",
    "PySide6.QtConcurrent", "PySide6.QtDataVisualization", "PySide6.QtDBus",
    "PySide6.QtGraphs", "PySide6.QtHttpServer", "PySide6.QtLocation",
    "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets", "PySide6.QtNetwork",
    "PySide6.QtNfc", "PySide6.QtOpenGL", "PySide6.QtOpenGLWidgets",
    "PySide6.QtPdf", "PySide6.QtPdfWidgets", "PySide6.QtPositioning",
    "PySide6.QtPrintSupport", "PySide6.QtQml", "PySide6.QtQmlModels",
    "PySide6.QtQmlNetwork", "PySide6.QtQuick", "PySide6.QtQuick3D",
    "PySide6.QtQuickControls2", "PySide6.QtQuickWidgets",
    "PySide6.QtRemoteObjects", "PySide6.QtScxml", "PySide6.QtSensors",
    "PySide6.QtSerialPort", "PySide6.QtSpatialAudio", "PySide6.QtSql",
    "PySide6.QtStateMachine", "PySide6.QtSvg", "PySide6.QtSvgWidgets",
    "PySide6.QtTest", "PySide6.QtTextToSpeech", "PySide6.QtWebChannel",
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebSockets", "PySide6.QtXml",
]

analysis = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[(str(root / "assets" / "tierpop.ico"), "assets")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excluded_modules,
    noarchive=False,
    optimize=0,
)

# PySide6's hook may collect optional Qt runtime libraries, plugins, and
# translations even when their Python modules are excluded. Prune by the
# destination name in the frozen package, not by the source file path.
drop_binaries = {
    "pyside6/qt6network.dll",
    "pyside6/qtnetwork.pyd",
    "pyside6/qt6opengl.dll",
    "pyside6/qt6pdf.dll",
    "pyside6/qt6qml.dll",
    "pyside6/qt6qmlmeta.dll",
    "pyside6/qt6qmlmodels.dll",
    "pyside6/qt6qmlworkerscript.dll",
    "pyside6/qt6quick.dll",
    "pyside6/qt6svg.dll",
    "pyside6/qt6virtualkeyboard.dll",
    "pyside6/opengl32sw.dll",
}

required_plugins = {
    "pyside6/plugins/platforms/qwindows.dll",
    "pyside6/plugins/imageformats/qgif.dll",
    "pyside6/plugins/imageformats/qico.dll",
    "pyside6/plugins/imageformats/qjpeg.dll",
    "pyside6/plugins/imageformats/qwebp.dll",
}


def keep_entry(entry):
    destination = entry[0].replace(chr(92), "/").lower()

    if destination in drop_binaries:
        return False

    if destination.startswith("pyside6/plugins/"):
        return destination in required_plugins

    if destination.startswith("pyside6/translations/"):
        return False

    return True


analysis.binaries = [
    entry for entry in analysis.binaries if keep_entry(entry)
]
analysis.datas = [
    entry for entry in analysis.datas if keep_entry(entry)
]

pyz = PYZ(analysis.pure)

exe = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name="TierPOP",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(root / "assets" / "tierpop.ico"),
)
