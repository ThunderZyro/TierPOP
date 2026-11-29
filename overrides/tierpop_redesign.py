from __future__ import annotations

"""In-app TierPOP redesign.

This module is copied into the reconstructed app by overrides/apply_redesign.py.
The original editor and project format stay intact; this layer adds navigation,
collections, an embedded design page, a guide, zoom controls, and motion.
"""

from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse
import json
import urllib.request

from PySide6.QtCore import Qt, QEvent, QPropertyAnimation, QEasingCurve, QTimer, QUrl, QRect, QPoint, QMimeData, QObject, QThread, Signal, Slot, QStandardPaths
from PySide6.QtGui import QColor, QDesktopServices, QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QSlider, QSpinBox, QStackedWidget,
    QVBoxLayout, QWidget, QSizePolicy,
)

from tierpop_features import (
    DARK_PALETTES, LIGHT_PALETTES, MINECRAFT_ENTITIES,
    POPULAR_GAME_CHARACTERS, build_google_images_query, google_images_url,
    normalize_design_config,
)


PALWORLD_PALS = [
    ("Lamball", "The fluffy starter"),
    ("Cattiva", "The energetic cat"),
    ("Chikipi", "The tiny chicken"),
    ("Foxparks", "The fire fox"),
    ("Lifmunk", "The leafy squirrel"),
    ("Fuack", "The little water bird"),
    ("Sparkit", "The electric cat"),
    ("Tanzee", "The monkey with a rifle"),
    ("Rooby", "The red fox"),
    ("Pengullet", "The waddling penguin"),
    ("Gumoss", "The leafy blob"),
    ("Daedream", "The dreamy night pal"),
    ("Depresso", "The permanently tired one"),
    ("Cremis", "The fluffy fox"),
    ("Nox", "The shadow fox"),
    ("Fuddler", "The digging mole"),
    ("Killamari", "The floating squid"),
    ("Tocotoco", "The explosive bird"),
    ("Flopie", "The floating bunny"),
    ("Mozzarina", "The milk cow"),
    ("Caprity", "The berry goat"),
    ("Eikthyrdeer", "The antlered mount"),
    ("Nitewing", "The early-game flyer"),
    ("Galeclaw", "The gliding bird"),
    ("Direhowl", "The fast wolf"),
    ("Tombat", "The sonar bat"),
    ("Dumud", "The mud fish"),
    ("Digtoise", "The spinning turtle"),
    ("Chillet", "The frosty noodle dragon"),
    ("Arsox", "The fire deer"),
    ("Broncherry", "The giant plant horse"),
    ("Incineram", "The fire demon"),
    ("Leezpunk", "The punk lizard"),
    ("Anubis", "The desert guardian"),
    ("Grizzbolt", "The minigun bear"),
    ("Jormuntide", "The sea serpent"),
    ("Faleris", "The blazing bird"),
    ("Kitsun", "The night fox"),
    ("Warsect", "The armored beetle"),
    ("Orserk", "The thunder dragon"),
    ("Shadowbeak", "The dark bird"),
    ("Frostallion", "The ice unicorn"),
    ("Jetragon", "The legendary jet dragon"),
    ("Paladius", "The holy knight"),
    ("Necromus", "The dark knight"),
]

PALWORLD_ICON_URLS = {
    "Lamball": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SheepBall_icon_normal.webp",
    "Cattiva": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PinkCat_icon_normal.webp",
    "Chikipi": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ChickenPal_icon_normal.webp",
    "Foxparks": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kitsunebi_icon_normal.webp",
    "Lifmunk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Carbunclo_icon_normal.webp",
    "Fuack": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BluePlatypus_icon_normal.webp",
    "Sparkit": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecCat_icon_normal.webp",
    "Tanzee": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Monkey_icon_normal.webp",
    "Rooby": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlameBambi_icon_normal.webp",
    "Pengullet": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Penguin_icon_normal.webp",
    "Gumoss": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PlantSlime_icon_normal.webp",
    "Daedream": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DreamDemon_icon_normal.webp",
    "Depresso": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NegativeKoala_icon_normal.webp",
    "Cremis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WoolFox_icon_normal.webp",
    "Nox": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NightFox_icon_normal.webp",
    "Fuddler": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CuteMole_icon_normal.webp",
    "Killamari": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NegativeOctopus_icon_normal.webp",
    "Tocotoco": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ColorfulBird_icon_normal.webp",
    "Flopie": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerRabbit_icon_normal.webp",
    "Mozzarina": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CowPal_icon_normal.webp",
    "Caprity": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BerryGoat_icon_normal.webp",
    "Eikthyrdeer": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Deer_icon_normal.webp",
    "Nitewing": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HawkBird_icon_normal.webp",
    "Galeclaw": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Eagle_icon_normal.webp",
    "Direhowl": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Garm_icon_normal.webp",
    "Tombat": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CatBat_icon_normal.webp",
    "Dumud": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LazyCatfish_icon_normal.webp",
    "Digtoise": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DrillGame_icon_normal.webp",
    "Chillet": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WeaselDragon_icon_normal.webp",
    "Arsox": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlameBuffalo_icon_normal.webp",
    "Broncherry": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SakuraSaurus_icon_normal.webp",
    "Incineram": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Baphomet_icon_normal.webp",
    "Leezpunk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LizardMan_icon_normal.webp",
    "Anubis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Anubis_icon_normal.webp",
    "Grizzbolt": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecPanda_icon_normal.webp",
    "Jormuntide": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Umihebi_icon_normal.webp",
    "Faleris": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Horus_icon_normal.webp",
    "Kitsun": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_AmaterasuWolf_icon_normal.webp",
    "Warsect": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HerculesBeetle_icon_normal.webp",
    "Orserk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderDragonMan_icon_normal.webp",
    "Shadowbeak": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackGriffon_icon_normal.webp",
    "Frostallion": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceHorse_icon_normal.webp",
    "Jetragon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_JetDragon_icon_normal.webp",
    "Paladius": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SaintCentaur_icon_normal.webp",
    "Necromus": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackCentaur_icon_normal.webp",
}

MINECRAFT_ICON_URLS = {
    "Creeper": "https://skinrender.dev/render/mob/creeper/head?size=128",
    "Zombie": "https://skinrender.dev/render/mob/zombie/head?size=128",
    "Skeleton": "https://skinrender.dev/render/mob/skeleton/head?size=128",
    "Spider": "https://skinrender.dev/render/mob/spider/head?size=128",
    "Enderman": "https://skinrender.dev/render/mob/enderman/head?size=128",
    "Slime": "https://skinrender.dev/render/mob/slime/head?size=128",
    "Pig": "https://skinrender.dev/render/mob/pig/head?size=128",
    "Cow": "https://skinrender.dev/render/mob/cow/head?size=128",
    "Sheep": "https://skinrender.dev/render/mob/sheep/head?size=128",
    "Chicken": "https://skinrender.dev/render/mob/chicken/head?size=128",
    "Wolf": "https://skinrender.dev/render/mob/wolf/head?size=128",
    "Villager": "https://skinrender.dev/render/mob/villager/head?size=128",
}

ALLOWED_GALLERY_HOSTS = {"cdn.paldb.cc", "skinrender.dev"}


class GalleryThumbnailReceiver(QObject):
    """GUI-thread receiver for thumbnail bytes and progress updates."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window

    @Slot(str, object)
    def image_ready(self, image_key, payload):
        _tp_show_thumbnail(self.window, image_key, payload)

    @Slot(int, int)
    def progress_updated(self, done, total):
        labels = getattr(self.window, "_tp_thumbnail_labels", {})
        self.window._tp_collection_count.setText(
            f"{len(labels)} characters · Loading artwork {done}/{total}"
            if done < total else f"{len(labels)} characters · Artwork loaded"
        )


class GalleryThumbnailLoader(QObject):
    """Fetch only approved public thumbnail hosts, off the GUI thread."""

    imageReady = Signal(str, object)
    progress = Signal(int, int)
    finished = Signal()

    def __init__(self, jobs, cache_dir: Path, parent=None):
        super().__init__(parent)
        self.jobs = dict(jobs)
        self.cache_dir = cache_dir

    def _fetch_one(self, item):
        key, url = item
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_GALLERY_HOSTS:
            return key, b""
        safe_key = "".join(ch if ch.isalnum() else "_" for ch in key)
        cache_file = self.cache_dir / f"{safe_key}.thumbnail"
        try:
            if cache_file.is_file() and cache_file.stat().st_size <= 2_000_000:
                payload = cache_file.read_bytes()
            else:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "TierPOP/0.6.0 (character gallery thumbnail)"},
                )
                with urllib.request.urlopen(request, timeout=8) as response:
                    final_host = urlparse(response.geturl()).hostname
                    if final_host not in ALLOWED_GALLERY_HOSTS:
                        return key, b""
                    payload = response.read(2_000_001)
                if not payload or len(payload) > 2_000_000:
                    return key, b""
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                cache_file.write_bytes(payload)
            image = QImage.fromData(payload)
            if image.isNull():
                return key, b""
            return key, payload
        except Exception:
            return key, b""

    @Slot()
    def run(self):
        total = len(self.jobs)
        done = 0
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(self._fetch_one, item) for item in self.jobs.items()]
            for future in as_completed(futures):
                try:
                    key, payload = future.result()
                except Exception:
                    key, payload = "", b""
                if key and payload:
                    self.imageReady.emit(key, payload)
                done += 1
                self.progress.emit(done, total)
        self.finished.emit()


REDESIGN_QSS = r"""
QMainWindow { background: #0d1018; }
QFrame#tpSidebar { background: #111521; border-right: 1px solid #252b3c; }
QLabel#tpLogo { color: #ffffff; font-size: 21pt; font-weight: 950; letter-spacing: 1px; }
QLabel#tpLogoSub { color: #8992aa; font-size: 8pt; }
QLabel#tpEyebrow { color: #a99aff; font-size: 8pt; font-weight: 900; letter-spacing: 2px; }
QLabel#tpHero { color: #ffffff; font-size: 27pt; font-weight: 900; }
QLabel#tpSubhero { color: #aab2c6; font-size: 10pt; }
QPushButton#tpNav { text-align: left; padding: 12px 14px; border: 1px solid transparent; background: transparent; color: #aab2c6; font-weight: 700; }
QPushButton#tpNav:hover { background: #1d2332; color: #ffffff; }
QPushButton#tpNav:checked { background: #292442; border: 1px solid #50427d; color: #ffffff; }
QFrame#tpFeatureCard { background: #171d2a; border: 1px solid #30394d; border-radius: 18px; }
QFrame#tpFeatureCard:hover { border: 1px solid #8b75e8; }
QLabel#tpCardTitle { color: #ffffff; font-size: 16pt; font-weight: 850; }
QLabel#tpCardText { color: #aab2c6; font-size: 9pt; }
QFrame#tpSurface { background: #171d2a; border: 1px solid #30394d; border-radius: 16px; }
QFrame#tpCharacterCard { background: #171d2a; border: 1px solid #30394d; border-radius: 12px; }
QFrame#tpCharacterCard:hover { background: #20283a; border: 1px solid #8b75e8; }
QLabel#tpCharacterName { color: #f5f6fb; font-weight: 800; }
QLabel#tpCharacterKind { color: #8792ab; font-size: 8pt; }
QPushButton#tpPrimary { background: #8c6cf0; color: #ffffff; border: 1px solid #a18afa; font-weight: 850; padding: 11px 16px; border-radius: 10px; }
QPushButton#tpPrimary:hover { background: #9b7cf8; }
QPushButton#tpSecondary { background: #242b3c; color: #edf0fa; border: 1px solid #3a455d; font-weight: 750; padding: 10px 14px; border-radius: 10px; }
QPushButton#tpSecondary:hover { background: #303950; border-color: #7765ba; }
QLineEdit#tpSearch, QComboBox#tpControl, QSpinBox#tpControl { background: #101521; color: #f5f6fb; border: 1px solid #3a455d; border-radius: 9px; padding: 8px 10px; min-height: 20px; }
QSlider#tpZoom::groove:horizontal { height: 6px; background: #343b50; border-radius: 3px; }
QSlider#tpZoom::handle:horizontal { background: #a18afa; border: 2px solid #ffffff; width: 15px; margin: -6px 0; border-radius: 8px; }
QLabel#tpSection { color: #f2f4fb; font-size: 13pt; font-weight: 850; }
QLabel#tpMuted { color: #8e98b0; }
QFrame#dropZone[tpDropHover="true"], QFrame#tray[tpDropHover="true"] { background: rgba(139,108,240,35); border: 2px dashed #a18afa; border-radius: 12px; }
QFrame#tile[tpDragging="true"] { border: 2px solid #c5b8ff; }
QFrame#tile[tpDropping="true"] { border: 2px solid #a18afa; }
"""

def normalize_scale(value) -> float:
    try:
        scale = float(value)
    except (TypeError, ValueError):
        scale = 1.0
    return max(0.65, min(1.60, scale))


def _make_scroll_page():
    page = QWidget()
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(0)
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    body = QWidget()
    layout = QVBoxLayout(body)
    layout.setContentsMargins(30, 26, 30, 32)
    layout.setSpacing(18)
    scroll.setWidget(body)
    outer.addWidget(scroll)
    return page, layout


def _heading(title, subtitle=""):
    block = QWidget()
    layout = QVBoxLayout(block)
    layout.setContentsMargins(0, 0, 0, 8)
    layout.setSpacing(6)
    title_label = QLabel(title)
    title_label.setObjectName("tpHero")
    title_label.setWordWrap(True)
    layout.addWidget(title_label)
    if subtitle:
        sub = QLabel(subtitle)
        sub.setObjectName("tpSubhero")
        sub.setWordWrap(True)
        layout.addWidget(sub)
    return block


def _eyebrow(text):
    label = QLabel(text.upper())
    label.setObjectName("tpEyebrow")
    return label


def _make_button(text, callback, primary=False):
    button = QPushButton(text)
    button.setObjectName("tpPrimary" if primary else "tpSecondary")
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.clicked.connect(callback)
    return button


def _add_shadow(widget, blur=28, y=8):
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, y)
    shadow.setColor(QColor(0, 0, 0, 85))
    widget.setGraphicsEffect(shadow)


def _feature_card(title, description, icon, action_text, callback, tint="#24213b"):
    card = QFrame()
    card.setObjectName("tpFeatureCard")
    card.setMinimumHeight(175)
    card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    card.setStyleSheet(f"QFrame#tpFeatureCard {{ background: {tint}; border: 1px solid #353c52; border-radius: 18px; }}")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(20, 18, 20, 18)
    layout.setSpacing(8)
    symbol = QLabel(icon)
    symbol.setStyleSheet("font-size: 26pt;")
    layout.addWidget(symbol)
    name = QLabel(title)
    name.setObjectName("tpCardTitle")
    layout.addWidget(name)
    desc = QLabel(description)
    desc.setObjectName("tpCardText")
    desc.setWordWrap(True)
    layout.addWidget(desc, 1)
    button = _make_button(action_text, callback, True)
    layout.addWidget(button, 0, Qt.AlignmentFlag.AlignLeft)
    _add_shadow(card, 20, 5)
    return card


def _set_page(window, name, animate=True):
    pages = getattr(window, "_tp_pages", {})
    stack = getattr(window, "_tp_stack", None)
    if name not in pages or stack is None:
        return
    page = pages[name]
    window._tp_active_page = name
    stack.setCurrentWidget(page)
    for key, button in getattr(window, "_tp_nav_buttons", {}).items():
        button.setChecked(key == name)
    if animate:
        effect = QGraphicsOpacityEffect(page)
        page.setGraphicsEffect(effect)
        effect.setOpacity(0.45)
        animation = QPropertyAnimation(effect, b"opacity", window)
        animation.setDuration(180)
        animation.setStartValue(0.45)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        def finish():
            page.setGraphicsEffect(None)
            animation.deleteLater()
        animation.finished.connect(finish)
        animation.start()
        window._tp_page_animation = animation
    if name == "board" and hasattr(window, "search_box"):
        window.search_box.setFocusPolicy(Qt.FocusPolicy.StrongFocus)


def _page_header(layout, eyebrow, title, subtitle):
    layout.addWidget(_eyebrow(eyebrow))
    layout.addWidget(_heading(title, subtitle))


def _tp_new_board(window):
    window.new_board()
    _set_page(window, "board")


def _build_home(window):
    page, layout = _make_scroll_page()
    layout.addWidget(_eyebrow("TierPOP / your ranking playground"))
    layout.addWidget(_heading("Turn opinions into rankings.", "Pick a ready-made character pack, start from scratch, or continue your latest tier list. The internet does not need another argument — but here we are."))
    actions = QHBoxLayout()
    actions.addWidget(_make_button("＋  New blank tier list", lambda: _tp_new_board(window), True))
    actions.addWidget(_make_button("How do I use this?", lambda: _set_page(window, "guide")))
    actions.addStretch(1)
    layout.addLayout(actions)
    layout.addSpacing(8)
    layout.addWidget(_eyebrow("Jump straight in"))
    grid = QGridLayout()
    grid.setHorizontalSpacing(14)
    grid.setVerticalSpacing(14)
    grid.addWidget(_feature_card(
        "Minecraft Characters POP",
        "Rank mobs, bosses, villagers, legends, and questionable creepypastas.",
        "⛏️", "Explore Minecraft →", lambda: _tp_open_collection(window, "minecraft"), "#1c2c29"
    ), 0, 0)
    grid.addWidget(_feature_card(
        "Palworld Pals POP",
        "Build your Pal tier list. Friendship is temporary; S-tier is forever.",
        "🌴", "Explore Palworld →", lambda: _tp_open_collection(window, "palworld"), "#253023"
    ), 0, 1)
    grid.addWidget(_feature_card(
        "Game Characters POP",
        "Mario, Sonic, Pokémon, horror icons, and more familiar faces.",
        "🎮", "Explore characters →", lambda: _tp_open_collection(window, "games"), "#28233d"
    ), 1, 0)
    grid.addWidget(_feature_card(
        "Make your own POP",
        "Bring your own images, add text, build tiers, and make the rules.",
        "✨", "Open the editor →", lambda: _set_page(window, "board"), "#29243a"
    ), 1, 1)
    layout.addLayout(grid)
    recent = QFrame()
    recent.setObjectName("tpSurface")
    recent_layout = QHBoxLayout(recent)
    recent_layout.setContentsMargins(18, 14, 18, 14)
    text_col = QVBoxLayout()
    text_col.addWidget(QLabel("Already have a project?"))
    hint = QLabel("Open a saved board and pick up where you left off.")
    hint.setObjectName("tpMuted")
    text_col.addWidget(hint)
    recent_layout.addLayout(text_col, 1)
    recent_layout.addWidget(_make_button("Open project…", window.open_project))
    layout.addWidget(recent)
    layout.addStretch(1)
    return page


def _build_sidebar(window):
    sidebar = QFrame()
    sidebar.setObjectName("tpSidebar")
    sidebar.setFixedWidth(205)
    layout = QVBoxLayout(sidebar)
    layout.setContentsMargins(15, 22, 15, 16)
    layout.setSpacing(8)
    logo = QLabel("TierPOP")
    logo.setObjectName("tpLogo")
    layout.addWidget(logo)
    sub = QLabel("RANK. REARRANGE. REPEAT.")
    sub.setObjectName("tpLogoSub")
    layout.addWidget(sub)
    layout.addSpacing(26)
    nav_items = [
        ("home", "⌂   Home"),
        ("board", "▦   Editor"),
        ("design", "✦   Design Studio"),
        ("library", "▧   POP Library"),
        ("guide", "?   Quick Guide"),
    ]
    window._tp_nav_buttons = {}
    for key, label in nav_items:
        button = QPushButton(label)
        button.setObjectName("tpNav")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda checked=False, target=key: _set_page(window, target))
        layout.addWidget(button)
        window._tp_nav_buttons[key] = button
    layout.addStretch(1)
    badge = QLabel("MADE FOR VERY IMPORTANT RANKINGS")
    badge.setObjectName("tpLogoSub")
    badge.setWordWrap(True)
    layout.addWidget(badge)
    return sidebar


def _build_library(window):
    page, layout = _make_scroll_page()
    _page_header(layout, "The POP library", "Choose your universe.", "Pick a collection to browse its characters. Add one, add the whole pack, or find artwork online.")
    grid = QGridLayout()
    grid.setSpacing(14)
    cards = [
        ("⛏️", "Minecraft Characters POP", "Overworld, Nether, End, and the strange stuff.", "minecraft", "#1c2c29"),
        ("🌴", "Palworld Pals POP", "A Paldeck-sized amount of tier-list trouble.", "palworld", "#253023"),
        ("🎮", "Game Characters POP", "A grab bag of familiar game characters.", "games", "#28233d"),
    ]
    for index, (icon, title, desc, key, tint) in enumerate(cards):
        grid.addWidget(_feature_card(title, desc, icon, "Browse collection →", lambda k=key: _tp_open_collection(window, k), tint), index // 2, index % 2)
    layout.addLayout(grid)
    layout.addSpacing(10)
    layout.addWidget(_eyebrow("Bring your own images"))
    own = QFrame()
    own.setObjectName("tpSurface")
    own_l = QHBoxLayout(own)
    own_l.setContentsMargins(18, 15, 18, 15)
    own_txt = QVBoxLayout()
    own_txt.addWidget(QLabel("Your own collection"))
    sub = QLabel("Import images from your computer and build a custom POP.")
    sub.setObjectName("tpMuted")
    own_txt.addWidget(sub)
    own_l.addLayout(own_txt, 1)
    own_l.addWidget(_make_button("＋  Import images", lambda: _tp_import_images(window), True))
    layout.addWidget(own)
    layout.addStretch(1)
    return page


def _collection_data(key):
    if key == "minecraft":
        return "Minecraft Characters POP", "Minecraft", [
            (name, kind) for name, kind in MINECRAFT_ENTITIES
        ]
    if key == "palworld":
        return "Palworld Pals POP", "Palworld", list(PALWORLD_PALS)
    return "Game Characters POP", "Video games", [
        (name, game) for name, game in POPULAR_GAME_CHARACTERS
    ]


def _build_collection(window):
    page, layout = _make_scroll_page()
    top = QHBoxLayout()
    back = _make_button("←  All collections", lambda: _set_page(window, "library"))
    top.addWidget(back)
    top.addStretch(1)
    layout.addLayout(top)
    window._tp_collection_eyebrow = _eyebrow("Collection")
    layout.addWidget(window._tp_collection_eyebrow)
    window._tp_collection_title = QLabel("Choose a collection")
    window._tp_collection_title.setObjectName("tpHero")
    layout.addWidget(window._tp_collection_title)
    window._tp_collection_subtitle = QLabel("")
    window._tp_collection_subtitle.setObjectName("tpSubhero")
    window._tp_collection_subtitle.setWordWrap(True)
    layout.addWidget(window._tp_collection_subtitle)
    tools = QHBoxLayout()
    window._tp_collection_search = QLineEdit()
    window._tp_collection_search.setObjectName("tpSearch")
    window._tp_collection_search.setPlaceholderText("Search this collection…")
    window._tp_collection_search.textChanged.connect(lambda value: _tp_render_collection(window, value))
    tools.addWidget(window._tp_collection_search, 1)
    window._tp_add_all_button = _make_button("Add all to a new board", lambda: _tp_add_collection(window), True)
    tools.addWidget(window._tp_add_all_button)
    layout.addLayout(tools)
    window._tp_collection_count = QLabel("")
    window._tp_collection_count.setObjectName("tpMuted")
    layout.addWidget(window._tp_collection_count)
    window._tp_collection_credit = QLabel("")
    window._tp_collection_credit.setObjectName("tpMuted")
    window._tp_collection_credit.setOpenExternalLinks(True)
    layout.addWidget(window._tp_collection_credit)
    window._tp_thumbnail_labels = {}
    window._tp_thumbnail_thread = None
    grid_host = QWidget()
    window._tp_collection_grid = QGridLayout(grid_host)
    window._tp_collection_grid.setContentsMargins(0, 0, 0, 0)
    window._tp_collection_grid.setHorizontalSpacing(10)
    window._tp_collection_grid.setVerticalSpacing(10)
    layout.addWidget(grid_host)
    layout.addStretch(1)
    return page


def _tp_open_collection(window, key):
    window._tp_collection_key = key
    title, universe, entries = _collection_data(key)
    window._tp_collection_title.setText(title)
    window._tp_collection_eyebrow.setText(f"{universe} / character collection")
    window._tp_collection_subtitle.setText(
        f"{len(entries)} picks ready to rank. Browse the characters, add your favourites, or add the whole pack."
    )
    if key == "palworld":
        window._tp_collection_credit.setText(
            'Character data and icons: <a href="https://paldb.gg">PalDB.gg</a> · '
            'Unofficial fan resource, not affiliated with Pocketpair.'
        )
    elif key == "minecraft":
        window._tp_collection_credit.setText(
            'Mob previews: <a href="https://skinrender.dev">Skin Render</a> · '
            'Independent fan renderer, not affiliated with Mojang or Microsoft.'
        )
    else:
        window._tp_collection_credit.setText("Artwork links open Google Images in your browser.")
    window._tp_collection_search.clear()
    _tp_render_collection(window, "")
    _set_page(window, "collection")


def _tp_render_collection(window, query=""):
    grid = window._tp_collection_grid
    while grid.count():
        item = grid.takeAt(0)
        widget = item.widget()
        if widget:
            widget.deleteLater()
    window._tp_thumbnail_labels = {}
    _title, universe, entries = _collection_data(getattr(window, "_tp_collection_key", "minecraft"))
    q = str(query or "").casefold().strip()
    matches = [(name, kind) for name, kind in entries if q in name.casefold() or q in kind.casefold()]
    window._tp_collection_count.setText(f"{len(matches)} characters · Loading character artwork…")
    for index, (name, kind) in enumerate(matches):
        card = QFrame()
        card.setObjectName("tpCharacterCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)
        card_layout.setSpacing(7)

        picture = QLabel(name[:1].upper())
        picture.setAlignment(Qt.AlignmentFlag.AlignCenter)
        picture.setFixedSize(100, 100)
        picture.setStyleSheet(
            "background:#252d42; border:1px solid #3c4967; border-radius:14px; "
            "color:#c9bcff; font-size:28pt; font-weight:950;"
        )
        picture.setScaledContents(False)
        card_layout.addWidget(picture, 0, Qt.AlignmentFlag.AlignCenter)
        image_key = f"{getattr(window, '_tp_collection_key', 'minecraft')}:{name}"
        window._tp_thumbnail_labels[image_key] = picture

        name_label = QLabel(name)
        name_label.setObjectName("tpCharacterName")
        card_layout.addWidget(name_label)
        kind_label = QLabel(kind)
        kind_label.setObjectName("tpCharacterKind")
        kind_label.setWordWrap(True)
        card_layout.addWidget(kind_label)
        actions = QHBoxLayout()
        actions.addWidget(_make_button("＋ Add", lambda checked=False, n=name: _tp_add_character(window, n), True))
        actions.addWidget(_make_button("Find art ↗", lambda checked=False, n=name: _tp_find_art(window, n)))
        card_layout.addLayout(actions)
        grid.addWidget(card, index // 3, index % 3)
    QTimer.singleShot(0, lambda: _tp_start_thumbnail_loader(window))


def _tp_thumbnail_jobs(window):
    key = getattr(window, "_tp_collection_key", "minecraft")
    if key == "palworld":
        return {
            f"palworld:{name}": url
            for name, url in PALWORLD_ICON_URLS.items()
            if f"palworld:{name}" in window._tp_thumbnail_labels
        }
    if key == "minecraft":
        return {
            f"minecraft:{name}": url
            for name, url in MINECRAFT_ICON_URLS.items()
            if f"minecraft:{name}" in window._tp_thumbnail_labels
        }
    return {}


def _tp_show_thumbnail(window, image_key, payload):
    label = getattr(window, "_tp_thumbnail_labels", {}).get(image_key)
    if label is None or not payload:
        return
    image = QImage.fromData(payload)
    if image.isNull():
        return
    pixmap = QPixmap.fromImage(image).scaled(
        label.size(),
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    label.setText("")
    label.setPixmap(pixmap)


def _tp_start_thumbnail_loader(window):
    jobs = _tp_thumbnail_jobs(window)
    if not jobs:
        return
    existing = getattr(window, "_tp_thumbnail_thread", None)
    if existing is not None and existing.isRunning():
        window._tp_thumbnail_reload_pending = True
        return
    cache_dir = Path.home() / ".tierpop" / "gallery_cache"
    thread = QThread(window)
    worker = GalleryThumbnailLoader(jobs, cache_dir)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    receiver = GalleryThumbnailReceiver(window, window)
    window._tp_thumbnail_receiver = receiver
    worker.imageReady.connect(receiver.image_ready)
    worker.progress.connect(receiver.progress_updated)
    worker.finished.connect(thread.quit)
    thread.finished.connect(worker.deleteLater)
    def finish_thumbnail_thread():
        window._tp_thumbnail_thread = None
        if getattr(window, "_tp_thumbnail_reload_pending", False):
            window._tp_thumbnail_reload_pending = False
            _tp_start_thumbnail_loader(window)
    thread.finished.connect(finish_thumbnail_thread)
    thread.finished.connect(thread.deleteLater)
    window._tp_thumbnail_thread = thread
    thread.start()


def _tp_find_art(window, name):
    key = getattr(window, "_tp_collection_key", "minecraft")
    _, universe, _ = _collection_data(key)
    query = build_google_images_query(universe, name)
    QDesktopServices.openUrl(QUrl(google_images_url(query)))


def _tp_add_character(window, name):
    window.add_text_items_from_lines([name])
    _set_page(window, "board")


def _tp_add_collection(window):
    key = getattr(window, "_tp_collection_key", "minecraft")
    title, universe, entries = _collection_data(key)
    previous = set(window.items)
    window.new_board()
    if previous and set(window.items) == previous:
        # The user cancelled the unsaved-changes prompt.
        _set_page(window, "collection")
        return
    window.project_title.setText(f"{universe} Tier List")
    window.add_text_items_from_lines([name for name, _kind in entries])
    _set_page(window, "board")


def _tp_import_images(window):
    _set_page(window, "board")
    window.add_images()


def _build_design(window):
    page, layout = _make_scroll_page()
    _page_header(layout, "Make it yours", "Design Studio", "Your design controls live right here in TierPOP. No popup window. No hunting through menus.")
    card = QFrame()
    card.setObjectName("tpSurface")
    form = QGridLayout(card)
    form.setContentsMargins(22, 20, 22, 20)
    form.setHorizontalSpacing(18)
    form.setVerticalSpacing(16)

    def label(text):
        item = QLabel(text)
        item.setStyleSheet("font-weight: 800; color: #e9eaf3;")
        return item

    window._tp_theme_combo = QComboBox()
    window._tp_theme_combo.setObjectName("tpControl")
    window._tp_theme_combo.addItems(["Dark", "Light"])
    window._tp_theme_combo.setCurrentText("Light" if getattr(window, "_current_theme", "dark") == "light" else "Dark")
    window._tp_preset_combo = QComboBox()
    window._tp_preset_combo.setObjectName("tpControl")
    window._tp_preset_combo.addItems(list(DARK_PALETTES.keys()))
    current_preset = window._design_config.get("preset", "Claude warm")
    window._tp_preset_combo.setCurrentText(current_preset if current_preset in DARK_PALETTES else "Claude warm")
    window._tp_font_combo = QComboBox()
    window._tp_font_combo.setObjectName("tpControl")
    window._tp_font_combo.addItems(["Figtree", "Segoe UI", "Arial", "Inter", "Verdana"])
    window._tp_font_combo.setCurrentText(window._design_config.get("font_family", "Figtree"))
    window._tp_fit_combo = QComboBox()
    window._tp_fit_combo.setObjectName("tpControl")
    window._tp_fit_combo.addItems(["Contain", "Cover"])
    window._tp_fit_combo.setCurrentText(window._design_config.get("image_fit", "Contain"))
    window._tp_radius_spin = QSpinBox()
    window._tp_radius_spin.setObjectName("tpControl")
    window._tp_radius_spin.setRange(0, 28)
    window._tp_radius_spin.setValue(int(window._design_config.get("corner_radius", 12)))
    window._tp_border_spin = QSpinBox()
    window._tp_border_spin.setObjectName("tpControl")
    window._tp_border_spin.setRange(0, 5)
    window._tp_border_spin.setValue(int(window._design_config.get("border_width", 1)))

    controls = [
        ("Interface", window._tp_theme_combo),
        ("Color preset", window._tp_preset_combo),
        ("Main font", window._tp_font_combo),
        ("Image fitting", window._tp_fit_combo),
        ("Corner radius", window._tp_radius_spin),
        ("Border thickness", window._tp_border_spin),
    ]
    for index, (title, control) in enumerate(controls):
        row, col = divmod(index, 2)
        form.addWidget(label(title), row * 2, col)
        form.addWidget(control, row * 2 + 1, col)

    preview = QFrame()
    preview.setObjectName("tpFeatureCard")
    preview.setMinimumHeight(90)
    p_layout = QHBoxLayout(preview)
    p_layout.addWidget(QLabel("S"), 0)
    preview_text = QLabel("Your tier list, but with taste.")
    preview_text.setObjectName("tpCardTitle")
    p_layout.addWidget(preview_text, 1)
    form.addWidget(preview, 6, 0, 1, 2)

    apply_button = _make_button("Apply design", lambda: _tp_apply_design(window), True)
    reset_button = _make_button("Reset controls", lambda: _tp_reset_design_controls(window))
    form.addWidget(apply_button, 7, 0)
    form.addWidget(reset_button, 7, 1)
    layout.addWidget(card)
    hint = QLabel("Tip: change the preset and hit Apply. Your next saved project keeps these design settings.")
    hint.setObjectName("tpMuted")
    layout.addWidget(hint)
    layout.addStretch(1)
    return page


def _tp_reset_design_controls(window):
    window._tp_theme_combo.setCurrentText("Dark")
    window._tp_preset_combo.setCurrentText("Claude warm")
    window._tp_font_combo.setCurrentText("Figtree")
    window._tp_fit_combo.setCurrentText("Contain")
    window._tp_radius_spin.setValue(12)
    window._tp_border_spin.setValue(1)


def _tp_apply_design(window):
    config = deepcopy(window._design_config)
    preset = window._tp_preset_combo.currentText()
    config["preset"] = preset
    config["palettes"] = {
        "dark": deepcopy(DARK_PALETTES[preset]),
        "light": deepcopy(LIGHT_PALETTES[preset]),
    }
    config["font_family"] = window._tp_font_combo.currentText()
    config["image_fit"] = window._tp_fit_combo.currentText()
    config["corner_radius"] = window._tp_radius_spin.value()
    config["border_width"] = window._tp_border_spin.value()
    window._design_config = normalize_design_config(config)
    window.settings.setValue("design/config", json.dumps(window._design_config))
    theme = window._tp_theme_combo.currentText().lower()
    window.set_theme(theme, persist=True)
    window._refresh_all_tiles()
    window._mark_dirty()
    window.statusBar().showMessage("Design applied. Your board has had a glow-up. ✨", 4500)


def _guide_card(number, title, body, shortcut=""):
    card = QFrame()
    card.setObjectName("tpSurface")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 16, 18, 16)
    layout.setSpacing(7)
    top = QHBoxLayout()
    badge = QLabel(number)
    badge.setStyleSheet("background:#3b315e; color:#d7ccff; font-weight:900; padding:5px 9px; border-radius:8px;")
    top.addWidget(badge, 0, Qt.AlignmentFlag.AlignTop)
    title_label = QLabel(title)
    title_label.setObjectName("tpSection")
    top.addWidget(title_label, 1)
    if shortcut:
        short = QLabel(shortcut)
        short.setObjectName("tpMuted")
        top.addWidget(short)
    layout.addLayout(top)
    description = QLabel(body)
    description.setWordWrap(True)
    description.setObjectName("tpMuted")
    layout.addWidget(description)
    return card


def _build_guide(window):
    page, layout = _make_scroll_page()
    _page_header(layout, "No manual? Now there is one.", "The TierPOP field guide.", "A quick tour from blank board to extremely confident opinion.")
    steps = [
        ("01", "Start with a board or a POP pack", "Home has ready-made Minecraft, Palworld, and game-character packs. Choose one to load its character names, or hit New blank tier list to start with an empty board."),
        ("02", "Add your images", "In Editor, press Add images or drag image files from File Explorer into Unranked. You can also add text tiles, paste images, or import a whole folder."),
        ("03", "Create and edit tiers", "Press Add tier. Click a tier's label to rename it and change its color. Use the arrows to move tiers and the × button to remove one."),
        ("04", "Rank with drag and drop", "Grab a tile and drag it into a tier. Hold Ctrl while clicking to multi-select; hold Shift to select a range. Right-click a tile for more actions. Dropped tiles animate into place."),
        ("05", "Change tile size", "Use the Zoom slider above the board, or hold Ctrl and roll the mouse wheel over the editor. The size is saved automatically."),
        ("06", "Make it look good", "Open Design Studio in the left sidebar. Change the theme, palette, font, image fit, corners, and borders, then press Apply design. It stays inside the app."),
        ("07", "Save and export", "Save project stores an editable .tierpop file. Save as template keeps a reusable layout. Export PNG creates a picture you can share."),
        ("08", "Fix your mistakes", "Undo and Redo are in the editor toolbar. Ctrl+Z undoes; Ctrl+Y redoes. Ctrl+S saves, Ctrl+O opens, Ctrl+A selects all, and Escape clears selection."),
    ]
    for number, title, body in steps:
        layout.addWidget(_guide_card(number, title, body))
    layout.addWidget(_make_button("Okay, let's rank things →", lambda: _set_page(window, "board"), True), 0, Qt.AlignmentFlag.AlignLeft)
    layout.addStretch(1)
    return page


def _install_zoom_controls(window, editor_page):
    scale = normalize_scale(window.settings.value("ui/tile_scale", 1.0))
    window.tile_scale = scale
    root_layout = editor_page.layout()
    if root_layout is None:
        return
    strip = QFrame()
    strip.setObjectName("tpSurface")
    row = QHBoxLayout(strip)
    row.setContentsMargins(12, 7, 12, 7)
    row.setSpacing(9)
    title = QLabel("TILE SIZE")
    title.setObjectName("tpMuted")
    row.addWidget(title)
    minus = QPushButton("−")
    minus.setFixedWidth(34)
    minus.setObjectName("tpSecondary")
    minus.clicked.connect(lambda: _tp_set_tile_scale(window, window.tile_scale - 0.05))
    row.addWidget(minus)
    window._tp_zoom_slider = QSlider(Qt.Orientation.Horizontal)
    window._tp_zoom_slider.setObjectName("tpZoom")
    window._tp_zoom_slider.setRange(65, 160)
    window._tp_zoom_slider.setValue(round(scale * 100))
    window._tp_zoom_slider.setMinimumWidth(140)
    window._tp_zoom_slider.valueChanged.connect(lambda value: _tp_set_tile_scale(window, value / 100.0))
    row.addWidget(window._tp_zoom_slider, 1)
    plus = QPushButton("+")
    plus.setFixedWidth(34)
    plus.setObjectName("tpSecondary")
    plus.clicked.connect(lambda: _tp_set_tile_scale(window, window.tile_scale + 0.05))
    row.addWidget(plus)
    window._tp_zoom_label = QLabel(f"{round(scale * 100)}%")
    window._tp_zoom_label.setMinimumWidth(44)
    row.addWidget(window._tp_zoom_label)
    hint = QLabel("Ctrl + scroll to zoom")
    hint.setObjectName("tpMuted")
    row.addWidget(hint)
    root_layout.insertWidget(2, strip)
    _tp_set_tile_scale(window, scale, persist=False)


def _tp_set_tile_scale(window, value, persist=True):
    scale = normalize_scale(value)
    window.tile_scale = scale
    base = {
        "small": (92, 94),
        "medium": (112, 112),
        "large": (140, 140),
    }.get(getattr(window, "tile_size", "medium"), (112, 112))
    window.tile_width = max(60, round(base[0] * scale))
    window.tile_height = max(62, round(base[1] * scale))
    for tile in getattr(window, "tiles", {}).values():
        tile.apply_size(window.tile_size)
    for zone in getattr(window, "zones", {}).values():
        zone._reflow_tiles()
    if persist and hasattr(window, "settings"):
        window.settings.setValue("ui/tile_scale", scale)
    slider = getattr(window, "_tp_zoom_slider", None)
    if slider and slider.value() != round(scale * 100):
        slider.blockSignals(True)
        slider.setValue(round(scale * 100))
        slider.blockSignals(False)
    label = getattr(window, "_tp_zoom_label", None)
    if label:
        label.setText(f"{round(scale * 100)}%")
    return scale


def _tp_animate_tiles(window, old_positions):
    animations = getattr(window, "_tp_animations", None)
    if animations is None:
        animations = []
        window._tp_animations = animations
    for item_id, old_global in old_positions.items():
        tile = window.tiles.get(item_id)
        if tile is None or tile.parentWidget() is None or not tile.isVisible():
            continue
        parent = tile.parentWidget()
        target = QRect(tile.geometry())
        start = QRect(parent.mapFromGlobal(old_global), target.size())
        if start.topLeft() == target.topLeft():
            continue
        effect = QGraphicsOpacityEffect(tile)
        tile.setGraphicsEffect(effect)
        effect.setOpacity(0.65)
        tile.setProperty("tpDropping", True)
        tile.style().unpolish(tile)
        tile.style().polish(tile)
        move = QPropertyAnimation(tile, b"geometry", window)
        move.setDuration(240)
        move.setStartValue(start)
        move.setEndValue(target)
        move.setEasingCurve(QEasingCurve.Type.OutCubic)
        fade = QPropertyAnimation(effect, b"opacity", window)
        fade.setDuration(240)
        fade.setStartValue(0.65)
        fade.setEndValue(1.0)
        fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        # A small group keeps both motion and fade synchronized.
        from PySide6.QtCore import QParallelAnimationGroup
        group = QParallelAnimationGroup(window)
        group.addAnimation(move)
        group.addAnimation(fade)
        def finished(t=tile, g=group):
            t.setGraphicsEffect(None)
            t.setProperty("tpDropping", False)
            t.style().unpolish(t)
            t.style().polish(t)
            if g in window._tp_animations:
                window._tp_animations.remove(g)
            g.deleteLater()
        group.finished.connect(finished)
        animations.append(group)
        group.start()


def _install_drop_feedback(drop_cls):
    old_drop = drop_cls.dropEvent

    def set_highlight(zone, active):
        if not hasattr(zone, "_tp_base_style"):
            zone._tp_base_style = zone.styleSheet()
        if active:
            tint = "rgba(139,108,240,38)"
            zone.setStyleSheet(
                zone._tp_base_style +
                f"\nQFrame#{zone.objectName()} {{ background: {tint}; border: 2px dashed #a18afa; border-radius: 12px; }}"
            )
        else:
            zone.setStyleSheet(zone._tp_base_style)

    def drag_enter(self, event):
        if event.mimeData().hasFormat("application/x-tierpop-item") or self._image_paths_from_mime(event.mimeData()):
            set_highlight(self, True)
            event.acceptProposedAction()
        else:
            event.ignore()

    def drag_move(self, event):
        if event.mimeData().hasFormat("application/x-tierpop-item") or self._image_paths_from_mime(event.mimeData()):
            set_highlight(self, True)
            event.acceptProposedAction()
        else:
            event.ignore()

    def drag_leave(self, event):
        set_highlight(self, False)
        event.accept()

    def drop(self, event):
        try:
            old_drop(self, event)
        finally:
            set_highlight(self, False)

    drop_cls.dragEnterEvent = drag_enter
    drop_cls.dragMoveEvent = drag_move
    drop_cls.dragLeaveEvent = drag_leave
    drop_cls.dropEvent = drop


def install(namespace):
    """Patch TierPOP's existing window classes after main.py has loaded."""
    window_cls = namespace["TierPOPWindow"]
    tile_cls = namespace["ItemTile"]
    drop_cls = namespace["DropZone"]
    old_build_ui = window_cls._build_ui
    old_open_design = window_cls.open_design_studio
    old_open_library = window_cls.open_image_library
    old_move_items = window_cls.move_items
    old_new_board = window_cls.new_board
    old_load_project = window_cls._load_project_file
    old_set_theme = window_cls.set_theme
    old_set_tile_size = window_cls.set_tile_size
    old_apply_size = tile_cls.apply_size
    old_mouse_move = tile_cls.mouseMoveEvent

    def build_ui(self):
        old_build_ui(self)
        editor_page = self.takeCentralWidget()
        self._tp_editor_page = editor_page
        self._tp_active_page = "home"
        self._tp_animations = []
        self._tp_pages = {}
        host = QWidget()
        host_layout = QHBoxLayout(host)
        host_layout.setContentsMargins(0, 0, 0, 0)
        host_layout.setSpacing(0)
        sidebar = _build_sidebar(self)
        host_layout.addWidget(sidebar)
        stack = QStackedWidget()
        stack.setObjectName("tpPageStack")
        self._tp_stack = stack
        self._tp_pages = {
            "home": _build_home(self),
            "board": editor_page,
            "design": _build_design(self),
            "library": _build_library(self),
            "collection": _build_collection(self),
            "guide": _build_guide(self),
        }
        for page in self._tp_pages.values():
            stack.addWidget(page)
        host_layout.addWidget(stack, 1)
        self.setCentralWidget(host)
        self.menuBar().setVisible(False)
        _install_zoom_controls(self, editor_page)
        app = QApplication.instance()
        if app:
            app.installEventFilter(self)
        _set_page(self, "home", animate=False)

    def set_theme(self, theme, persist=True):
        result = old_set_theme(self, theme, persist)
        app = QApplication.instance()
        if app:
            app.setStyleSheet(app.styleSheet() + REDESIGN_QSS)
        return result

    def set_tile_size(self, size, persist=True):
        result = old_set_tile_size(self, size, persist)
        if hasattr(self, "tile_scale"):
            _tp_set_tile_scale(self, self.tile_scale, persist=False)
        return result

    def event_filter(self, watched, event):
        if (
            event.type() == QEvent.Type.Wheel
            and getattr(self, "_tp_active_page", "") == "board"
            and (event.modifiers() & Qt.KeyboardModifier.ControlModifier)
        ):
            delta = event.angleDelta().y()
            if delta:
                step = 0.05 if delta > 0 else -0.05
                _tp_set_tile_scale(self, self.tile_scale + step)
                event.accept()
                return True
        return False

    def open_design(self):
        _set_page(self, "design")

    def open_library(self):
        _set_page(self, "library")

    def new_board(self):
        result = old_new_board(self)
        _set_page(self, "board")
        return result

    def load_project(self, *args, **kwargs):
        result = old_load_project(self, *args, **kwargs)
        _set_page(self, "board")
        return result

    def move_items(self, item_ids, target_zone_id, index=None):
        ids = [str(value) for value in item_ids]
        old_positions = {}
        for item_id in ids:
            tile = self.tiles.get(item_id)
            if tile and tile.isVisible():
                old_positions[item_id] = tile.mapToGlobal(QPoint(0, 0))
        result = old_move_items(self, item_ids, target_zone_id, index)
        if old_positions:
            QTimer.singleShot(0, lambda: _tp_animate_tiles(self, old_positions))
        return result

    def apply_scaled_size(self, size):
        old_apply_size(self, size)
        scale = normalize_scale(getattr(self.main_window, "tile_scale", 1.0))
        width, height, preview_width, preview_height = namespace["TILE_SIZES"].get(
            size, namespace["TILE_SIZES"]["medium"]
        )
        width = round(width * scale)
        height = round(height * scale)
        preview_width = round(preview_width * scale)
        preview_height = round(preview_height * scale)
        self.setFixedSize(width, height)
        self.preview.setFixedSize(preview_width, preview_height)
        self.caption.setMaximumWidth(preview_width)
        self.remove_button.move(width - round(24 * scale), round(3 * scale))
        self.remove_button.raise_()
        self._load_preview()

    def animated_mouse_move(self, event):
        if not (event.buttons() & Qt.MouseButton.LeftButton) or self.drag_start is None:
            return
        if (event.position().toPoint() - self.drag_start).manhattanLength() < QApplication.startDragDistance():
            return
        drag = QDrag(self)
        mime = QMimeData()
        selected = self.main_window.selected_item_ids
        dragged_ids = [
            item_id for item_id in self.main_window._ordered_item_ids() if item_id in selected
        ] if self.item_id in selected else [self.item_id]
        mime.setData(namespace["MIME_ITEM"], json.dumps(dragged_ids).encode("utf-8"))
        drag.setMimeData(mime)
        preview = self.grab()
        drag.setPixmap(preview)
        drag.setHotSpot(event.position().toPoint())
        self.setProperty("tpDragging", True)
        self.style().unpolish(self)
        self.style().polish(self)
        try:
            drag.exec(Qt.DropAction.MoveAction)
        finally:
            self.setProperty("tpDragging", False)
            self.style().unpolish(self)
            self.style().polish(self)
            self.drag_start = None

    window_cls._build_ui = build_ui
    window_cls.set_theme = set_theme
    window_cls.set_tile_size = set_tile_size
    window_cls.eventFilter = event_filter
    window_cls.open_design_studio = open_design
    window_cls.open_image_library = open_library
    window_cls.new_board = new_board
    window_cls._load_project_file = load_project
    window_cls.move_items = move_items
    tile_cls.apply_size = apply_scaled_size
    tile_cls.mouseMoveEvent = animated_mouse_move
    _install_drop_feedback(drop_cls)
