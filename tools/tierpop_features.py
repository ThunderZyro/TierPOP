from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from urllib.parse import quote_plus

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QFontDatabase
from PySide6.QtWidgets import (
    QComboBox, QColorDialog, QDialog, QDialogButtonBox, QFileDialog,
    QFormLayout, QFrame, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

MINECRAFT_ENTITIES = [
    ("Steve", "Minecraft character"),
    ("Alex", "Minecraft character"),
    ("Herobrine", "Minecraft myth / creepypasta"),
    ("Entity 303", "Minecraft creepypasta"),
    ("Null", "Minecraft creepypasta"),
    ("White Enderman", "Minecraft fan entity"),
    ("Giant", "Minecraft hostile mob"),
    ("Cave Dweller", "Minecraft horror mod entity"),
    ("The Man From The Fog", "Minecraft horror mod entity"),
    ("The Mimic", "Minecraft horror mod entity"),
    ("Creeper", "Minecraft mob"),
    ("Enderman", "Minecraft mob"),
    ("Ender Dragon", "Minecraft boss"),
    ("Wither", "Minecraft boss"),
    ("Warden", "Minecraft mob"),
    ("Wither Skeleton", "Minecraft mob"),
    ("Wither Skeleton Skull", "Minecraft item"),
    ("Skeleton", "Minecraft mob"),
    ("Zombie", "Minecraft mob"),
    ("Drowned", "Minecraft mob"),
    ("Husk", "Minecraft mob"),
    ("Stray", "Minecraft mob"),
    ("Bogged", "Minecraft mob"),
    ("Phantom", "Minecraft mob"),
    ("Blaze", "Minecraft mob"),
    ("Ghast", "Minecraft mob"),
    ("Magma Cube", "Minecraft mob"),
    ("Slime", "Minecraft mob"),
    ("Witch", "Minecraft mob"),
    ("Evoker", "Minecraft mob"),
    ("Pillager", "Minecraft mob"),
    ("Vindicator", "Minecraft mob"),
    ("Ravager", "Minecraft mob"),
    ("Guardian", "Minecraft mob"),
    ("Elder Guardian", "Minecraft mob"),
    ("Shulker", "Minecraft mob"),
    ("Silverfish", "Minecraft mob"),
    ("Endermite", "Minecraft mob"),
    ("Piglin", "Minecraft mob"),
    ("Piglin Brute", "Minecraft mob"),
    ("Hoglin", "Minecraft mob"),
    ("Zoglin", "Minecraft mob"),
    ("Villager", "Minecraft character"),
    ("Iron Golem", "Minecraft mob"),
    ("Snow Golem", "Minecraft mob"),
    ("Axolotl", "Minecraft mob"),
    ("Allay", "Minecraft mob"),
    ("Sniffer", "Minecraft mob"),
    ("Copper Golem", "Minecraft mob"),
    ("Chicken Jockey", "Minecraft mob"),
    ("Wither Storm", "Minecraft Story Mode boss"),
    ("The Killer Bunny", "Minecraft easter egg"),
    ("Giant Alex", "Minecraft creepypasta"),
    ("Entity 404", "Minecraft creepypasta"),
    ("Rainbow Steve", "Minecraft fan character"),
    ("Green Steve", "Minecraft fan character"),
    ("The Blood Golem", "Minecraft fan entity"),
    ("Skeleton Horse", "Minecraft mob"),
    ("Zombie Villager", "Minecraft mob"),
    ("Ender Dragon Egg", "Minecraft item"),
]

POPULAR_GAME_CHARACTERS = [
    ("Mario", "Super Mario"),
    ("Luigi", "Super Mario"),
    ("Princess Peach", "Super Mario"),
    ("Bowser", "Super Mario"),
    ("Sonic", "Sonic the Hedgehog"),
    ("Shadow", "Sonic the Hedgehog"),
    ("Tails", "Sonic the Hedgehog"),
    ("Pikachu", "Pokémon"),
    ("Charizard", "Pokémon"),
    ("Mewtwo", "Pokémon"),
    ("Sans", "Undertale"),
    ("Papyrus", "Undertale"),
    ("Freddy Fazbear", "Five Nights at Freddy's"),
    ("Bonnie", "Five Nights at Freddy's"),
    ("Chica", "Five Nights at Freddy's"),
    ("Foxy", "Five Nights at Freddy's"),
    ("Jonesy", "Fortnite"),
    ("Peely", "Fortnite"),
    ("Lara Croft", "Tomb Raider"),
    ("Master Chief", "Halo"),
    ("Steve", "Minecraft"),
    ("Jett", "Valorant"),
    ("Sage", "Valorant"),
    ("Tracer", "Overwatch"),
    ("D.Va", "Overwatch"),
    ("Sub-Zero", "Mortal Kombat"),
    ("Scorpion", "Mortal Kombat"),
    ("Kratos", "God of War"),
    ("Atreus", "God of War"),
    ("Geralt", "The Witcher"),
    ("Kirby", "Kirby"),
    ("Link", "The Legend of Zelda"),
    ("Zelda", "The Legend of Zelda"),
    ("Chell", "Portal"),
    ("GLaDOS", "Portal"),
]

def build_google_images_query(game: str, character: str) -> str:
    """Build the human-readable query sent to Google Images."""
    game = " ".join(str(game or "").split())
    character = " ".join(str(character or "").split())
    return " ".join(part for part in (game, character) if part).strip()

def google_images_url(query: str) -> str:
    """Open Google Images in the user's browser; no brittle scraping or API key."""
    return "https://www.google.com/search?tbm=isch&q=" + quote_plus(str(query).strip())

def image_catalog() -> list[dict[str, str]]:
    rows = [
        {
            "name": name,
            "game": "Minecraft",
            "kind": kind,
            "query": build_google_images_query("Minecraft", name),
        }
        for name, kind in MINECRAFT_ENTITIES
    ]
    rows.extend(
        {
            "name": name,
            "game": game,
            "kind": f"{game} character",
            "query": build_google_images_query(game, name),
        }
        for name, game in POPULAR_GAME_CHARACTERS
    )
    return rows

DARK_PALETTES = {
    "Claude warm": {
        "background": "#191817", "surface": "#252320", "button": "#34312D",
        "row": "#2B2824", "tile": "#211F1C", "border": "#49443D",
        "text": "#F4F0E8", "muted": "#B4AA9D", "accent": "#D97757",
        "tier_text": "#171411",
    },
    "Midnight": {
        "background": "#11131A", "surface": "#191C26", "button": "#282D3B",
        "row": "#1B1E29", "tile": "#252A37", "border": "#3A4155",
        "text": "#E9EAF2", "muted": "#8E95A8", "accent": "#A78BFA",
        "tier_text": "#171923",
    },
    "Lavender": {
        "background": "#171522", "surface": "#211E32", "button": "#302B48",
        "row": "#29243C", "tile": "#211D35", "border": "#4B4268",
        "text": "#F2EEFF", "muted": "#B0A6CB", "accent": "#B49AFF",
        "tier_text": "#171323",
    },
    "Pixel world": {
        "background": "#101A18", "surface": "#182824", "button": "#254038",
        "row": "#20332D", "tile": "#172620", "border": "#3B5C4E",
        "text": "#ECF8EF", "muted": "#9DBBA9", "accent": "#84D69B",
        "tier_text": "#102018",
    },
    "Neon arcade": {
        "background": "#101019", "surface": "#1C1B2E", "button": "#2C2B45",
        "row": "#24223B", "tile": "#19182B", "border": "#48416E",
        "text": "#F2EEFF", "muted": "#ADA5C8", "accent": "#44E5D1",
        "tier_text": "#101019",
    },
}
LIGHT_PALETTES = {
    "Claude warm": {
        "background": "#FAF9F5", "surface": "#F2F0E9", "button": "#E8E5DC",
        "row": "#FFFFFF", "tile": "#FFFFFF", "border": "#DED9CE",
        "text": "#181715", "muted": "#69645C", "accent": "#D97757",
        "tier_text": "#171411",
    },
    "Midnight": {
        "background": "#F1F3F8", "surface": "#FFFFFF", "button": "#E6E9F1",
        "row": "#FFFFFF", "tile": "#F8F9FC", "border": "#D3D8E4",
        "text": "#24283A", "muted": "#727A90", "accent": "#7050D5",
        "tier_text": "#171923",
    },
    "Lavender": {
        "background": "#F5F1FF", "surface": "#FFFFFF", "button": "#EDE6FF",
        "row": "#FFFFFF", "tile": "#FBF9FF", "border": "#DCD2F2",
        "text": "#29213A", "muted": "#766A91", "accent": "#7654C8",
        "tier_text": "#171323",
    },
    "Pixel world": {
        "background": "#EFF7F1", "surface": "#FFFFFF", "button": "#DFEEE3",
        "row": "#FFFFFF", "tile": "#F8FCF9", "border": "#C9DFD0",
        "text": "#1C3026", "muted": "#617C6B", "accent": "#278955",
        "tier_text": "#102018",
    },
    "Neon arcade": {
        "background": "#F2F1FA", "surface": "#FFFFFF", "button": "#E5E2F4",
        "row": "#FFFFFF", "tile": "#FAF9FF", "border": "#D5D0EB",
        "text": "#25213B", "muted": "#716B8D", "accent": "#167E83",
        "tier_text": "#101019",
    },
}

DEFAULT_DESIGN_CONFIG = {
    "preset": "Claude warm",
    "palettes": {"dark": deepcopy(DARK_PALETTES["Claude warm"]), "light": deepcopy(LIGHT_PALETTES["Claude warm"])},
    "font_family": "Figtree",
    "heading_font": "Source Serif 4",
    "corner_radius": 12,
    "image_radius": 8,
    "border_width": 1,
    "image_fit": "Contain",
}

def normalize_design_config(loaded: dict | None) -> dict:
    """Sanitize serialized user/project styling and preserve safe defaults."""
    config = deepcopy(DEFAULT_DESIGN_CONFIG)
    if isinstance(loaded, dict):
        if isinstance(loaded.get("preset"), str) and loaded["preset"] in DARK_PALETTES:
            config["preset"] = loaded["preset"]
        for key in ("font_family", "heading_font"):
            value = loaded.get(key)
            if isinstance(value, str) and value.strip() and len(value) <= 80:
                config[key] = value.strip()
        for key, low, high in (("corner_radius", 0, 24), ("image_radius", 0, 24), ("border_width", 0, 4)):
            try:
                config[key] = max(low, min(high, int(loaded.get(key, config[key]))))
            except (TypeError, ValueError):
                pass
        if loaded.get("image_fit") in {"Contain", "Cover"}:
            config["image_fit"] = loaded["image_fit"]
        palettes = loaded.get("palettes", {})
        if isinstance(palettes, dict):
            for mode in ("dark", "light"):
                incoming = palettes.get(mode, {})
                if not isinstance(incoming, dict):
                    continue
                for color_key in config["palettes"][mode]:
                    candidate = incoming.get(color_key)
                    color = QColor(str(candidate)) if candidate is not None else QColor()
                    if color.isValid():
                        config["palettes"][mode][color_key] = color.name()
    return config

def load_design_config(settings) -> dict:
    """Load the user's persistent design settings without trusting malformed values."""
    import json
    raw = settings.value("design/config", "")
    if raw:
        try:
            return normalize_design_config(json.loads(str(raw)))
        except (TypeError, ValueError):
            pass
    return deepcopy(DEFAULT_DESIGN_CONFIG)

def custom_stylesheet(base_stylesheet: str, theme: str, config: dict) -> str:
    palette = config.get("palettes", {}).get(theme, DEFAULT_DESIGN_CONFIG["palettes"]["dark"])
    font = str(config.get("font_family") or "Figtree").replace('"', "")
    radius = int(config.get("corner_radius", 12))
    image_radius = int(config.get("image_radius", 8))
    border_width = int(config.get("border_width", 1))
    extra = f"""
    QWidget {{ color: {palette['text']}; font-family: "{font}", "Segoe UI", Arial, sans-serif; }}
    QMainWindow, QWidget#root {{ background: {palette['background']}; }}
    QFrame#topbar, QFrame#toolbar, QFrame#panel {{ background: {palette['surface']}; border-color: {palette['border']}; border-radius: {radius}px; }}
    QPushButton, QToolButton {{ background: {palette['button']}; color: {palette['text']}; border: {border_width}px solid {palette['border']}; border-radius: {image_radius}px; }}
    QPushButton:hover, QToolButton:hover {{ border-color: {palette['accent']}; }}
    QPushButton#primary {{ background: {palette['accent']}; color: {palette['tier_text']}; border-color: {palette['accent']}; }}
    QLineEdit, QComboBox, QSpinBox {{ background: {palette['surface']}; color: {palette['text']}; border: {border_width}px solid {palette['border']}; border-radius: {image_radius}px; selection-background-color: {palette['accent']}; }}
    QFrame#tierRow {{ background: {palette['row']}; border-color: {palette['border']}; border-radius: {radius}px; }}
    QFrame#tray {{ background: {palette['surface']}; border-color: {palette['border']}; border-radius: {radius}px; }}
    QFrame#tile {{ background: {palette['tile']}; border: {border_width}px solid {palette['border']}; border-radius: {image_radius}px; }}
    QFrame#tile:hover, QFrame#tile[selected="true"] {{ border-color: {palette['accent']}; }}
    QLabel#tilePreview {{ background: {palette['surface']}; border-radius: {image_radius}px; }}
    QLabel#brandAccent {{ color: {palette['accent']}; }}
    QLabel#subtitle, QLabel#muted, QLabel#tileCaption {{ color: {palette['muted']}; }}
    QStatusBar {{ background: {palette['surface']}; color: {palette['muted']}; }}
    QToolTip {{ color: {palette['text']}; background: {palette['surface']}; border: 1px solid {palette['border']}; }}
    """
    return base_stylesheet + "\n" + extra

class ImageLibraryDialog(QDialog):
    """Paginated local image/template catalogue with one-click Google Images searches."""
    importRequested = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("TierPOP · Image Library")
        self.resize(1080, 760)
        self.setMinimumSize(760, 560)
        self.catalog = image_catalog()
        self.page_size = 12
        self.page = 0
        self.filtered: list[dict[str, str]] = []

        root = QVBoxLayout(self)
        heading = QLabel("Image Library")
        heading.setStyleSheet("font-size: 22pt; font-weight: 700;")
        root.addWidget(heading)
        subtitle = QLabel("Browse starter characters, search Google Images, then import the images you download.")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #92929B;")
        root.addWidget(subtitle)

        controls = QHBoxLayout()
        self.category = QComboBox()
        self.category.addItems(["All templates", "Minecraft entities", "Game characters"])
        self.category.currentIndexChanged.connect(self._refresh)
        controls.addWidget(self.category)
        self.filter_box = QLineEdit()
        self.filter_box.setPlaceholderText("Filter templates by name or game…")
        self.filter_box.setClearButtonEnabled(True)
        self.filter_box.textChanged.connect(self._refresh)
        controls.addWidget(self.filter_box, 1)
        root.addLayout(controls)

        custom_group = QGroupBox("Search any game or character")
        custom_layout = QHBoxLayout(custom_group)
        self.game_box = QLineEdit()
        self.game_box.setPlaceholderText("Game name (e.g. Minecraft)")
        self.character_box = QLineEdit()
        self.character_box.setPlaceholderText("Character or entity (e.g. Herobrine)")
        custom_layout.addWidget(self.game_box, 1)
        custom_layout.addWidget(self.character_box, 1)
        self.google_button = QPushButton("Search Google Images ↗")
        self.google_button.setObjectName("primary")
        self.google_button.clicked.connect(self._search_custom)
        custom_layout.addWidget(self.google_button)
        root.addWidget(custom_group)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(8, 8, 8, 8)
        self.grid.setSpacing(12)
        self.scroll.setWidget(self.grid_host)
        root.addWidget(self.scroll, 1)

        footer = QHBoxLayout()
        self.previous_button = QPushButton("← Previous")
        self.previous_button.clicked.connect(self._previous)
        self.page_label = QLabel("Page 1 / 1")
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.next_button = QPushButton("Next →")
        self.next_button.clicked.connect(self._next)
        footer.addWidget(self.previous_button)
        footer.addStretch(1)
        footer.addWidget(self.page_label)
        footer.addStretch(1)
        footer.addWidget(self.next_button)
        close_button = QPushButton("Done")
        close_button.clicked.connect(self.accept)
        footer.addWidget(close_button)
        root.addLayout(footer)
        self._refresh()

    def _refresh(self, *_args):
        query = self.filter_box.text().casefold().strip()
        category = self.category.currentText()
        rows = self.catalog
        if category == "Minecraft entities":
            rows = [row for row in rows if row["game"] == "Minecraft"]
        elif category == "Game characters":
            rows = [row for row in rows if row["game"] != "Minecraft"]
        if query:
            rows = [row for row in rows if query in row["name"].casefold() or query in row["game"].casefold() or query in row["kind"].casefold()]
        self.filtered = rows
        pages = max(1, (len(rows) + self.page_size - 1) // self.page_size)
        self.page = max(0, min(self.page, pages - 1))
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        begin = self.page * self.page_size
        for index, entry in enumerate(rows[begin:begin + self.page_size]):
            self._add_card(entry, index // 3, index % 3)
        self.page_label.setText(f"Page {self.page + 1} / {pages}  ·  {len(rows)} templates")
        self.previous_button.setEnabled(self.page > 0)
        self.next_button.setEnabled(self.page + 1 < pages)

    def _add_card(self, entry: dict[str, str], row: int, column: int):
        card = QFrame()
        card.setObjectName("panel")
        card.setFrameShape(QFrame.Shape.StyledPanel)
        card.setStyleSheet("QFrame#panel { border: 1px solid palette(mid); border-radius: 12px; }")
        layout = QVBoxLayout(card)
        tag = QLabel(entry["game"].upper())
        tag.setStyleSheet("font-size: 8pt; font-weight: 700; color: #D97757;")
        layout.addWidget(tag)
        title = QLabel(entry["name"])
        title.setStyleSheet("font-size: 14pt; font-weight: 700;")
        layout.addWidget(title)
        kind = QLabel(entry["kind"])
        kind.setWordWrap(True)
        kind.setStyleSheet("color: #92929B;")
        layout.addWidget(kind)
        query = QLabel(f'Google Images: {entry["query"]}')
        query.setWordWrap(True)
        query.setStyleSheet("font-size: 8pt; color: #92929B;")
        layout.addWidget(query, 1)
        actions = QHBoxLayout()
        search = QPushButton("Google Images ↗")
        search.clicked.connect(lambda _checked=False, q=entry["query"]: QDesktopServices.openUrl(QUrl(google_images_url(q))))
        actions.addWidget(search)
        add = QPushButton("Import image…")
        add.clicked.connect(lambda _checked=False, name=entry["name"]: self._import_local_image(name))
        actions.addWidget(add)
        layout.addLayout(actions)
        self.grid.addWidget(card, row, column)

    def _search_custom(self):
        query = build_google_images_query(self.game_box.text(), self.character_box.text())
        if not query:
            query = self.filter_box.text().strip()
        if not query:
            self.game_box.setFocus()
            return
        QDesktopServices.openUrl(QUrl(google_images_url(query)))

    def _import_local_image(self, suggested_name: str):
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            f"Import downloaded image for {suggested_name}",
            str(Path.home() / "Downloads"),
            "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif);;All files (*.*)",
        )
        if paths:
            self.importRequested.emit(paths)

    def _previous(self):
        self.page = max(0, self.page - 1)
        self._refresh()

    def _next(self):
        self.page += 1
        self._refresh()

class DesignStudioDialog(QDialog):
    """Editor-wide design controls for themes, typography, frames and image fitting."""
    COLOR_FIELDS = (
        ("background", "App background"),
        ("surface", "Panels and controls"),
        ("row", "Tier row"),
        ("tile", "Image tile"),
        ("border", "Borders"),
        ("text", "Text"),
        ("muted", "Secondary text"),
        ("accent", "Accent"),
    )

    def __init__(self, config: dict, theme: str = "dark", parent=None):
        super().__init__(parent)
        self.setWindowTitle("TierPOP · Design Studio")
        self.resize(760, 680)
        self.theme = theme if theme in {"dark", "light"} else "dark"
        self.config = deepcopy(config)
        self.palette = dict(self.config["palettes"][self.theme])
        self.color_buttons: dict[str, QPushButton] = {}

        root = QVBoxLayout(self)
        heading = QLabel("Design Studio")
        heading.setStyleSheet("font-size: 22pt; font-weight: 700;")
        root.addWidget(heading)
        intro = QLabel("Make the editor and exported tier-list images match your style.")
        intro.setStyleSheet("color: #92929B;")
        root.addWidget(intro)

        palette_group = QGroupBox("Color system")
        palette_layout = QVBoxLayout(palette_group)
        preset_row = QHBoxLayout()
        preset_row.addWidget(QLabel("Edit palette"))
        self.palette_mode = QComboBox()
        self.palette_mode.addItems(["Dark", "Light"])
        self.palette_mode.setCurrentText(self.theme.title())
        self.palette_mode.currentTextChanged.connect(self._change_palette_mode)
        preset_row.addWidget(self.palette_mode)
        preset_row.addWidget(QLabel("Starting design"))
        self.preset = QComboBox()
        self.preset.addItems(list(DARK_PALETTES.keys()))
        self.preset.setCurrentText(self.config.get("preset", "Claude warm"))
        self.preset.currentTextChanged.connect(self._choose_preset)
        preset_row.addWidget(self.preset, 1)
        palette_layout.addLayout(preset_row)
        colors = QGridLayout()
        for index, (key, label) in enumerate(self.COLOR_FIELDS):
            button = QPushButton()
            button.setMinimumHeight(38)
            button.clicked.connect(lambda _checked=False, field=key: self._choose_color(field))
            self.color_buttons[key] = button
            colors.addWidget(QLabel(label), index // 2, (index % 2) * 2)
            colors.addWidget(button, index // 2, (index % 2) * 2 + 1)
        palette_layout.addLayout(colors)
        root.addWidget(palette_group)

        type_group = QGroupBox("Typography and image finish")
        form = QFormLayout(type_group)
        self.body_font = QComboBox()
        self.heading_font = QComboBox()
        families = sorted(set(QFontDatabase.families()) | {
            "Figtree", "Source Serif 4", "Georgia", "Arial", "Segoe UI", "DejaVu Sans"
        }, key=str.casefold)
        self.body_font.addItems(families)
        self.heading_font.addItems(families)
        self.body_font.setCurrentText(self.config.get("font_family", "Figtree"))
        self.heading_font.setCurrentText(self.config.get("heading_font", "Source Serif 4"))
        form.addRow("Interface font", self.body_font)
        form.addRow("Heading / export font", self.heading_font)

        self.corner_radius = QSpinBox()
        self.corner_radius.setRange(0, 24)
        self.corner_radius.setSuffix(" px")
        self.corner_radius.setValue(int(self.config.get("corner_radius", 12)))
        form.addRow("Panel corner radius", self.corner_radius)
        self.image_radius = QSpinBox()
        self.image_radius.setRange(0, 24)
        self.image_radius.setSuffix(" px")
        self.image_radius.setValue(int(self.config.get("image_radius", 8)))
        form.addRow("Image / tile corner radius", self.image_radius)
        self.border_width = QSpinBox()
        self.border_width.setRange(0, 4)
        self.border_width.setSuffix(" px")
        self.border_width.setValue(int(self.config.get("border_width", 1)))
        form.addRow("Border thickness", self.border_width)
        self.image_fit = QComboBox()
        self.image_fit.addItems(["Contain", "Cover"])
        self.image_fit.setCurrentText(self.config.get("image_fit", "Contain"))
        form.addRow("Image fit", self.image_fit)
        root.addWidget(type_group)

        tip = QLabel("Claude-style starting point: Figtree-like interface text, a calm serif heading, warm paper, and a muted terracotta accent. The original Anthropic typefaces are not bundled.")
        tip.setWordWrap(True)
        tip.setStyleSheet("color: #92929B; padding: 8px;")
        root.addWidget(tip)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Apply)
        buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)
        self._refresh_color_buttons()

    def _change_palette_mode(self, label: str):
        self.config["palettes"][self.theme] = dict(self.palette)
        self.theme = "light" if label.casefold() == "light" else "dark"
        self.palette = dict(self.config["palettes"][self.theme])
        self._refresh_color_buttons()

    def _refresh_color_buttons(self):
        for key, button in self.color_buttons.items():
            color = QColor(self.palette.get(key, "#777777"))
            button.setText(color.name().upper())
            button.setStyleSheet(
                f"QPushButton {{ background: {color.name()}; color: {'#111111' if color.lightness() > 145 else '#FFFFFF'}; border: 1px solid #777777; border-radius: 8px; }}"
            )

    def _choose_color(self, key: str):
        color = QColorDialog.getColor(QColor(self.palette.get(key, "#777777")), self, f"Choose {key} color")
        if color.isValid():
            self.palette[key] = color.name()
            self._refresh_color_buttons()

    def _choose_preset(self, name: str):
        if name in DARK_PALETTES:
            source = DARK_PALETTES if self.theme == "dark" else LIGHT_PALETTES
            self.palette = dict(source[name])
            self._refresh_color_buttons()

    def result_config(self) -> dict:
        result = deepcopy(self.config)
        result["preset"] = self.preset.currentText()
        result["palettes"][self.theme] = dict(self.palette)
        result["font_family"] = self.body_font.currentText()
        result["heading_font"] = self.heading_font.currentText()
        result["corner_radius"] = self.corner_radius.value()
        result["image_radius"] = self.image_radius.value()
        result["border_width"] = self.border_width.value()
        result["image_fit"] = self.image_fit.currentText()
        return result
