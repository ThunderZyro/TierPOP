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
import hashlib
import json
import re
import shutil
import time
import urllib.error
import urllib.request

from PySide6.QtCore import Qt, QEvent, QPropertyAnimation, QEasingCurve, QTimer, QUrl, QRect, QPoint, QMimeData, QObject, QThread, Signal, Slot, QStandardPaths, QSize
from PySide6.QtGui import QColor, QDesktopServices, QDrag, QFont, QImage, QImageReader, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect, QGridLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QSlider, QSpinBox, QStackedWidget,
    QVBoxLayout, QWidget, QSizePolicy,
)

from tierpop_features import (
    DARK_PALETTES, LIGHT_PALETTES, MINECRAFT_ENTITIES,
    POPULAR_GAME_CHARACTERS, build_google_images_query, google_images_url,
    normalize_design_config,
)


PALWORLD_PALS = [
    ("Chikipi", "The tiny chicken"),
    ("Teafant", "Palworld Pal"),
    ("Vixy", "Palworld Pal"),
    ("Lamball", "The fluffy starter"),
    ("Mau", "Palworld Pal"),
    ("Jolthog", "Palworld Pal"),
    ("Lifmunk", "The leafy squirrel"),
    ("Sparkit", "The electric cat"),
    ("Depresso", "The permanently tired one"),
    ("Foxparks", "The fire fox"),
    ("Fuack", "The little water bird"),
    ("Clovee", "Palworld Pal"),
    ("Pengullet", "The waddling penguin"),
    ("Gumoss", "The leafy blob"),
    ("Hoocrates", "Palworld Pal"),
    ("Pupperai", "Palworld Pal"),
    ("Nox", "The shadow fox"),
    ("Daedream", "The dreamy night pal"),
    ("Tanzee", "The monkey with a rifle"),
    ("Cremis", "The fluffy fox"),
    ("Rushoar", "Palworld Pal"),
    ("Rooby", "The red fox"),
    ("Ribbuny", "Palworld Pal"),
    ("Jolthog Cryst", "Palworld Pal"),
    ("Swee", "Palworld Pal"),
    ("Tanzee Ignis", "Palworld Pal"),
    ("Woolipop", "Palworld Pal"),
    ("Kelpsea", "Palworld Pal"),
    ("Mozzarina", "The milk cow"),
    ("Fuddler", "The digging mole"),
    ("Hangyu", "Palworld Pal"),
    ("Killamari", "The floating squid"),
    ("Cattiva", "The energetic cat"),
    ("Mau Cryst", "Palworld Pal"),
    ("Celaray", "Palworld Pal"),
    ("Tocotoco", "The explosive bird"),
    ("Melpaca", "Palworld Pal"),
    ("Eikthyrdeer", "The antlered mount"),
    ("Flambelle", "Palworld Pal"),
    ("Bristla", "Palworld Pal"),
    ("Direhowl", "The fast wolf"),
    ("Leezpunk", "The punk lizard"),
    ("Flopie", "The floating bunny"),
    ("Jelliette", "Palworld Pal"),
    ("Leezpunk Ignis", "Palworld Pal"),
    ("Herbil", "Palworld Pal"),
    ("Cinnamoth", "Palworld Pal"),
    ("Caprity", "The berry goat"),
    ("Croajiro", "Palworld Pal"),
    ("Jellroy", "Palworld Pal"),
    ("Eikthyrdeer Terra", "Palworld Pal"),
    ("Galeclaw", "The gliding bird"),
    ("Nitewing", "The early-game flyer"),
    ("Gobfin", "Palworld Pal"),
    ("Killamari Primo", "Palworld Pal"),
    ("Gloopie", "Palworld Pal"),
    ("Amione", "Palworld Pal"),
    ("Hangyu Cryst", "Palworld Pal"),
    ("Foxparks Cryst", "Palworld Pal"),
    ("Pengullet Lux", "Palworld Pal"),
    ("Muffly", "Palworld Pal"),
    ("Kelpsea Ignis", "Palworld Pal"),
    ("Ribbuny Botan", "Palworld Pal"),
    ("Finsider", "Palworld Pal"),
    ("Surfent", "Palworld Pal"),
    ("Gobfin Ignis", "Palworld Pal"),
    ("Needoll", "Palworld Pal"),
    ("Turtacle", "Palworld Pal"),
    ("Dazzi", "Palworld Pal"),
    ("Snugloo", "Palworld Pal"),
    ("Celaray Lux", "Palworld Pal"),
    ("Cawgnito", "Palworld Pal"),
    ("Puffolt", "Palworld Pal"),
    ("Beegarde", "Palworld Pal"),
    ("Tombat", "The sonar bat"),
    ("Chillet", "The frosty noodle dragon"),
    ("Arsox", "The fire deer"),
    ("Kikit", "Palworld Pal"),
    ("Fuack Ignis", "Palworld Pal"),
    ("Dumud", "The mud fish"),
    ("Elphidran", "Palworld Pal"),
    ("Univolt", "Palworld Pal"),
    ("Robinquill", "Palworld Pal"),
    ("Wispaw", "Palworld Pal"),
    ("Finsider Ignis", "Palworld Pal"),
    ("Yakumo", "Palworld Pal"),
    ("Kingpaca", "Palworld Pal"),
    ("Dazemu", "Palworld Pal"),
    ("Sweepa", "Palworld Pal"),
    ("Gorirat", "Palworld Pal"),
    ("Munchill", "Palworld Pal"),
    ("Grintale", "Palworld Pal"),
    ("Loupmoon", "Palworld Pal"),
    ("Dinossom", "Palworld Pal"),
    ("Lovander", "Palworld Pal"),
    ("Wixen", "Palworld Pal"),
    ("Penking", "Palworld Pal"),
    ("Mossanda", "Palworld Pal"),
    ("Robinquill Terra", "Palworld Pal"),
    ("Katress", "Palworld Pal"),
    ("Woolipop Terra", "Palworld Pal"),
    ("Elgrove", "Palworld Pal"),
    ("Lunaris", "Palworld Pal"),
    ("Souffline", "Palworld Pal"),
    ("Lullu", "Palworld Pal"),
    ("Pyrin", "Palworld Pal"),
    ("Foxcicle", "Palworld Pal"),
    ("Fenglope", "Palworld Pal"),
    ("Chillet Ignis", "Palworld Pal"),
    ("Caprity Noct", "Palworld Pal"),
    ("Reindrix", "Palworld Pal"),
    ("Rayhound", "Palworld Pal"),
    ("Dazzi Noct", "Palworld Pal"),
    ("Valentail", "Palworld Pal"),
    ("Dinossom Lux", "Palworld Pal"),
    ("Gorirat Terra", "Palworld Pal"),
    ("Pyrin Noct", "Palworld Pal"),
    ("Croajiro Noct", "Palworld Pal"),
    ("Penking Lux", "Palworld Pal"),
    ("Surfent Terra", "Palworld Pal"),
    ("Azurobe", "Palworld Pal"),
    ("Xenovader", "Palworld Pal"),
    ("Sibelyx", "Palworld Pal"),
    ("Katress Ignis", "Palworld Pal"),
    ("Elizabee", "Palworld Pal"),
    ("Snock", "Palworld Pal"),
    ("Hoodle", "Palworld Pal"),
    ("Smokie", "Palworld Pal"),
    ("Slowatt", "Palworld Pal"),
    ("Mimog", "Palworld Pal"),
    ("Tarantriss", "Palworld Pal"),
    ("Petallia", "Palworld Pal"),
    ("Maraith", "Palworld Pal"),
    ("Carnibora", "Palworld Pal"),
    ("Beakon", "Palworld Pal"),
    ("Lapiron", "Palworld Pal"),
    ("Kitsun", "The night fox"),
    ("Polapup", "Palworld Pal"),
    ("Vanwyrm", "Palworld Pal"),
    ("Elphidran Aqua", "Palworld Pal"),
    ("Gloopie Primo", "Palworld Pal"),
    ("Dumud Gild", "Palworld Pal"),
    ("Smokie Cryst", "Palworld Pal"),
    ("Rayhound Cryst", "Palworld Pal"),
    ("Skutlass Ignis", "Palworld Pal"),
    ("Needoll Noct", "Palworld Pal"),
    ("Felbat", "Palworld Pal"),
    ("Bushi", "Palworld Pal"),
    ("Digtoise", "The spinning turtle"),
    ("Bakemi", "Palworld Pal"),
    ("Kingpaca Cryst", "Palworld Pal"),
    ("Shroomer", "Palworld Pal"),
    ("Prixter", "Palworld Pal"),
    ("Snock Lux", "Palworld Pal"),
    ("Wixen Noct", "Palworld Pal"),
    ("Vaelet", "Palworld Pal"),
    ("Incineram", "The fire demon"),
    ("Dogen", "Palworld Pal"),
    ("Shroomer Noct", "Palworld Pal"),
    ("Mossanda Lux", "Palworld Pal"),
    ("Vanwyrm Cryst", "Palworld Pal"),
    ("Skutlass", "Palworld Pal"),
    ("Leafan", "Palworld Pal"),
    ("Dynamoff", "Palworld Pal"),
    ("Prunelia", "Palworld Pal"),
    ("Broncherry", "The giant plant horse"),
    ("Solmora", "Palworld Pal"),
    ("Blazehowl", "Palworld Pal"),
    ("Tropicaw", "Palworld Pal"),
    ("Mammorest", "Palworld Pal"),
    ("Turtacle Terra", "Palworld Pal"),
    ("Nitemary Botan", "Palworld Pal"),
    ("Incineram Noct", "Palworld Pal"),
    ("Quivern Botan", "Palworld Pal"),
    ("Loupmoon Cryst", "Palworld Pal"),
    ("Warsect", "The armored beetle"),
    ("Blazehowl Noct", "Palworld Pal"),
    ("Icelyn", "Palworld Pal"),
    ("Nyafia", "Palworld Pal"),
    ("Palumba", "Palworld Pal"),
    ("Nitemary", "Palworld Pal"),
    ("Azurobe Cryst", "Palworld Pal"),
    ("Quivern", "Palworld Pal"),
    ("Suzaku", "Palworld Pal"),
    ("Bulldosu", "Palworld Pal"),
    ("Wistella", "Palworld Pal"),
    ("Gildra", "Palworld Pal"),
    ("Verdash", "Palworld Pal"),
    ("Starryon", "Palworld Pal"),
    ("Omascul", "Palworld Pal"),
    ("Helzephyr", "Palworld Pal"),
    ("Menasting", "Palworld Pal"),
    ("Pierdon", "Palworld Pal"),
    ("Polapup Terra", "Palworld Pal"),
    ("Relaxaurus", "Palworld Pal"),
    ("Broncherry Aqua", "Palworld Pal"),
    ("Mammorest Cryst", "Palworld Pal"),
    ("Reptyro", "Palworld Pal"),
    ("Ragnahawk", "Palworld Pal"),
    ("Cryolinx", "Palworld Pal"),
    ("Braloha", "Palworld Pal"),
    ("Grizzbolt", "The minigun bear"),
    ("Majex", "Palworld Pal"),
    ("Solmora Lux", "Palworld Pal"),
    ("Xenogard", "Palworld Pal"),
    ("Sootseer", "Palworld Pal"),
    ("Venusa", "Palworld Pal"),
    ("Helzephyr Lux", "Palworld Pal"),
    ("Fenglope Lux", "Palworld Pal"),
    ("Loomen", "Palworld Pal"),
    ("Ghangler", "Palworld Pal"),
    ("Sekhmet", "Palworld Pal"),
    ("Frostplume", "Palworld Pal"),
    ("Prixter Lux", "Palworld Pal"),
    ("Bushi Noct", "Palworld Pal"),
    ("Wumpo", "Palworld Pal"),
    ("Petallia Ignis", "Palworld Pal"),
    ("Lapure", "Palworld Pal"),
    ("Kitsun Noct", "Palworld Pal"),
    ("Tetroise", "Palworld Pal"),
    ("Splatterina", "Palworld Pal"),
    ("Relaxaurus Lux", "Palworld Pal"),
    ("Mycora", "Palworld Pal"),
    ("Moldron", "Palworld Pal"),
    ("Suzaku Aqua", "Palworld Pal"),
    ("Gildane", "Palworld Pal"),
    ("Ghangler Ignis", "Palworld Pal"),
    ("Whalaska", "Palworld Pal"),
    ("Sibelyx Primo", "Palworld Pal"),
    ("Menasting Terra", "Palworld Pal"),
    ("Warsect Terra", "Palworld Pal"),
    ("Bellanoir", "Palworld Pal"),
    ("Wumpo Botan", "Palworld Pal"),
    ("Reptyro Cryst", "Palworld Pal"),
    ("Jormuntide", "The sea serpent"),
    ("Beakon Cryst", "Palworld Pal"),
    ("Celesdir", "Palworld Pal"),
    ("Silvegis", "Palworld Pal"),
    ("Shadowbeak", "The dark bird"),
    ("Univolt Cryst", "Palworld Pal"),
    ("Roujay", "Palworld Pal"),
    ("Dupin", "Palworld Pal"),
    ("Dualith", "Palworld Pal"),
    ("Faleris", "The blazing bird"),
    ("Astegon", "Palworld Pal"),
    ("Anubis", "The desert guardian"),
    ("Cryolinx Terra", "Palworld Pal"),
    ("Pierdon Cryst", "Palworld Pal"),
    ("Faleris Aqua", "Palworld Pal"),
    ("Elgrove Cryst", "Palworld Pal"),
    ("Starryon Primo", "Palworld Pal"),
    ("Azurmane", "Palworld Pal"),
    ("Blazamut", "Palworld Pal"),
    ("Xenolord", "Palworld Pal"),
    ("Flaracle", "Palworld Pal"),
    ("Moldron Cryst", "Palworld Pal"),
    ("Whalaska Ignis", "Palworld Pal"),
    ("Selyne", "Palworld Pal"),
    ("Eidrolon", "Palworld Pal"),
    ("Renjishi", "Palworld Pal"),
    ("Solenne", "Palworld Pal"),
    ("Celesdir Noct", "Palworld Pal"),
    ("Knocklem", "Palworld Pal"),
    ("Dualith Noct", "Palworld Pal"),
    ("Lyleen", "Palworld Pal"),
    ("Ophydia", "Palworld Pal"),
    ("Lyleen Noct", "Palworld Pal"),
    ("Knocklem Ignis", "Palworld Pal"),
    ("Tetroise Primo", "Palworld Pal"),
    ("Necromus", "The dark knight"),
    ("Paladius", "The holy knight"),
    ("Jormuntide Ignis", "Palworld Pal"),
    ("Neptilius", "Palworld Pal"),
    ("Frostallion", "The ice unicorn"),
    ("Eidrolon Ignis", "Palworld Pal"),
    ("Bellanoir Libero", "Palworld Pal"),
    ("Orserk", "The thunder dragon"),
    ("Frostallion Noct", "Palworld Pal"),
    ("Blazamut Ryu", "Palworld Pal"),
    ("Hartalis", "Palworld Pal"),
    ("Silvance", "Palworld Pal"),
    ("Jetragon", "The legendary jet dragon"),
    ("Dandilord", "Palworld Pal"),
    ("Bastigor", "Palworld Pal"),
    ("Shaolong", "Palworld Pal"),
    ("Aegidron", "Palworld Pal"),
    ("Panthalus", "Palworld Pal"),
    ("Astralym", "Palworld Pal"),
]

PALWORLD_ICON_URLS = {
    "Chikipi": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ChickenPal_icon_normal.webp",
    "Teafant": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Ganesha_icon_normal.webp",
    "Vixy": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CuteFox_icon_normal.webp",
    "Lamball": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SheepBall_icon_normal.webp",
    "Mau": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Bastet_icon_normal.webp",
    "Jolthog": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Hedgehog_icon_normal.webp",
    "Lifmunk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Carbunclo_icon_normal.webp",
    "Sparkit": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecCat_icon_normal.webp",
    "Depresso": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NegativeKoala_icon_normal.webp",
    "Foxparks": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kitsunebi_icon_normal.webp",
    "Fuack": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BluePlatypus_icon_normal.webp",
    "Clovee": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CloverFairy_icon_normal.webp",
    "Pengullet": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Penguin_icon_normal.webp",
    "Gumoss": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PlantSlime_icon_normal.webp",
    "Hoocrates": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WizardOwl_icon_normal.webp",
    "Pupperai": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SamuraiDog_icon_normal.webp",
    "Nox": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NightFox_icon_normal.webp",
    "Daedream": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DreamDemon_icon_normal.webp",
    "Tanzee": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Monkey_icon_normal.webp",
    "Cremis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WoolFox_icon_normal.webp",
    "Rushoar": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Boar_icon_normal.webp",
    "Rooby": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlameBambi_icon_normal.webp",
    "Ribbuny": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PinkRabbit_icon_normal.webp",
    "Jolthog Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Hedgehog_Ice_icon_normal.webp",
    "Swee": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MopBaby_icon_normal.webp",
    "Tanzee Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Monkey_Fire_icon_normal.webp",
    "Woolipop": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SweetsSheep_icon_normal.webp",
    "Kelpsea": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kelpie_icon_normal.webp",
    "Mozzarina": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CowPal_icon_normal.webp",
    "Fuddler": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CuteMole_icon_normal.webp",
    "Hangyu": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WindChimes_icon_normal.webp",
    "Killamari": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NegativeOctopus_icon_normal.webp",
    "Cattiva": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PinkCat_icon_normal.webp",
    "Mau Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Bastet_Ice_icon_normal.webp",
    "Celaray": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlyingManta_icon_normal.webp",
    "Tocotoco": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ColorfulBird_icon_normal.webp",
    "Melpaca": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Alpaca_icon_normal.webp",
    "Eikthyrdeer": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Deer_icon_normal.webp",
    "Flambelle": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LavaGirl_icon_normal.webp",
    "Bristla": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LittleBriarRose_icon_normal.webp",
    "Direhowl": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Garm_icon_normal.webp",
    "Leezpunk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LizardMan_icon_normal.webp",
    "Flopie": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerRabbit_icon_normal.webp",
    "Jelliette": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_JellyfishFairy_icon_normal.webp",
    "Leezpunk Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LizardMan_Fire_icon_normal.webp",
    "Herbil": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LeafMomonga_icon_normal.webp",
    "Cinnamoth": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CuteButterfly_icon_normal.webp",
    "Caprity": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BerryGoat_icon_normal.webp",
    "Croajiro": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KendoFrog_icon_normal.webp",
    "Jellroy": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_JellyfishGhost_icon_normal.webp",
    "Eikthyrdeer Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Deer_Ground_icon_normal.webp",
    "Galeclaw": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Eagle_icon_normal.webp",
    "Nitewing": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HawkBird_icon_normal.webp",
    "Gobfin": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SharkKid_icon_normal.webp",
    "Killamari Primo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NegativeOctopus_Neutral_icon_normal.webp",
    "Gloopie": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_OctopusGirl_icon_normal.webp",
    "Amione": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ClioneTwins_icon_normal.webp",
    "Hangyu Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WindChimes_Ice_icon_normal.webp",
    "Foxparks Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kitsunebi_Ice_icon_normal.webp",
    "Pengullet Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Penguin_Electric_icon_normal.webp",
    "Muffly": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FluffyBird_icon_normal.webp",
    "Kelpsea Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kelpie_Fire_icon_normal.webp",
    "Ribbuny Botan": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PinkRabbit_Grass_icon_normal.webp",
    "Finsider": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_StuffedShark_icon_normal.webp",
    "Surfent": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Serpent_icon_normal.webp",
    "Gobfin Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SharkKid_Fire_icon_normal.webp",
    "Needoll": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CactusDoll_icon_normal.webp",
    "Turtacle": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_TentacleTurtle_icon_normal.webp",
    "Dazzi": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RaijinDaughter_icon_normal.webp",
    "Snugloo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SmallYeti_icon_normal.webp",
    "Celaray Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlyingManta_Thunder_icon_normal.webp",
    "Cawgnito": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DarkCrow_icon_normal.webp",
    "Puffolt": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecPomeranian_icon_normal.webp",
    "Beegarde": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SoldierBee_icon_normal.webp",
    "Tombat": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CatBat_icon_normal.webp",
    "Chillet": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WeaselDragon_icon_normal.webp",
    "Arsox": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlameBuffalo_icon_normal.webp",
    "Kikit": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SmallArmadillo_icon_normal.webp",
    "Fuack Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BluePlatypus_Fire_icon_normal.webp",
    "Dumud": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LazyCatfish_icon_normal.webp",
    "Elphidran": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FairyDragon_icon_normal.webp",
    "Univolt": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kirin_icon_normal.webp",
    "Robinquill": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RobinHood_icon_normal.webp",
    "Wispaw": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostBlackCat_icon_normal.webp",
    "Finsider Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_StuffedShark_Fire_icon_normal.webp",
    "Yakumo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GuardianDog_icon_normal.webp",
    "Kingpaca": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingAlpaca_icon_normal.webp",
    "Dazemu": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FeatherOstrich_icon_normal.webp",
    "Sweepa": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MopKing_icon_normal.webp",
    "Gorirat": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Gorilla_icon_normal.webp",
    "Munchill": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceCrocodile_icon_normal.webp",
    "Grintale": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NaughtyCat_icon_normal.webp",
    "Loupmoon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Werewolf_icon_normal.webp",
    "Dinossom": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerDinosaur_icon_normal.webp",
    "Lovander": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PinkLizard_icon_normal.webp",
    "Wixen": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FoxMage_icon_normal.webp",
    "Penking": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CaptainPenguin_icon_normal.webp",
    "Mossanda": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassPanda_icon_normal.webp",
    "Robinquill Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RobinHood_Ground_icon_normal.webp",
    "Katress": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CatMage_icon_normal.webp",
    "Woolipop Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SweetsSheep_Ground_icon_normal.webp",
    "Elgrove": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassMinotaur_icon_normal.webp",
    "Lunaris": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Mutant_icon_normal.webp",
    "Souffline": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DandelionGirl_icon_normal.webp",
    "Lullu": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LeafPrincess_icon_normal.webp",
    "Pyrin": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FireKirin_icon_normal.webp",
    "Foxcicle": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceFox_icon_normal.webp",
    "Fenglope": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FengyunDeeper_icon_normal.webp",
    "Chillet Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WeaselDragon_Fire_icon_normal.webp",
    "Caprity Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BerryGoat_Dark_icon_normal.webp",
    "Reindrix": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceDeer_icon_normal.webp",
    "Rayhound": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderDog_icon_normal.webp",
    "Dazzi Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RaijinDaughter_Water_icon_normal.webp",
    "Valentail": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LongCat_icon_normal.webp",
    "Dinossom Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerDinosaur_Electric_icon_normal.webp",
    "Gorirat Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Gorilla_Ground_icon_normal.webp",
    "Pyrin Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FireKirin_Dark_icon_normal.webp",
    "Croajiro Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KendoFrog_Dark_icon_normal.webp",
    "Penking Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CaptainPenguin_Black_icon_normal.webp",
    "Surfent Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Serpent_Ground_icon_normal.webp",
    "Azurobe": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlueDragon_icon_normal.webp",
    "Xenovader": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DarkAlien_icon_normal.webp",
    "Sibelyx": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteMoth_icon_normal.webp",
    "Katress Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CatMage_Fire_icon_normal.webp",
    "Elizabee": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_QueenBee_icon_normal.webp",
    "Snock": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecSnail_icon_normal.webp",
    "Hoodle": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HoodGhost_icon_normal.webp",
    "Smokie": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackPuppy_icon_normal.webp",
    "Slowatt": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecLizard_icon_normal.webp",
    "Mimog": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MimicDog_icon_normal.webp",
    "Tarantriss": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PurpleSpider_icon_normal.webp",
    "Petallia": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerDoll_icon_normal.webp",
    "Maraith": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostBeast_icon_normal.webp",
    "Carnibora": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_VenusFlytrap_icon_normal.webp",
    "Beakon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderBird_icon_normal.webp",
    "Lapiron": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BrownRabbit_icon_normal.webp",
    "Kitsun": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_AmaterasuWolf_icon_normal.webp",
    "Polapup": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceSeal_icon_normal.webp",
    "Vanwyrm": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BirdDragon_icon_normal.webp",
    "Elphidran Aqua": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FairyDragon_Water_icon_normal.webp",
    "Gloopie Primo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_OctopusGirl_Neutral_icon_normal.webp",
    "Dumud Gild": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LazyCatfish_Gold_icon_normal.webp",
    "Smokie Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackPuppy_Ice_icon_normal.webp",
    "Rayhound Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderDog_Ice_icon_normal.webp",
    "Skutlass Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SwordCutlassfish_Fire_icon_normal.webp",
    "Needoll Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CactusDoll_Dark_icon_normal.webp",
    "Felbat": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CatVampire_icon_normal.webp",
    "Bushi": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Ronin_icon_normal.webp",
    "Digtoise": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DrillGame_icon_normal.webp",
    "Bakemi": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_OniGhostGirl_icon_normal.webp",
    "Kingpaca Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingAlpaca_Ice_icon_normal.webp",
    "Shroomer": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MushroomDragon_icon_normal.webp",
    "Prixter": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ScorpionMan_icon_normal.webp",
    "Snock Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecSnail_Ground_icon_normal.webp",
    "Wixen Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FoxMage_Dark_icon_normal.webp",
    "Vaelet": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_VioletFairy_icon_normal.webp",
    "Incineram": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Baphomet_icon_normal.webp",
    "Dogen": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SifuDog_icon_normal.webp",
    "Shroomer Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MushroomDragon_Dark_icon_normal.webp",
    "Mossanda Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassPanda_Electric_icon_normal.webp",
    "Vanwyrm Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BirdDragon_Ice_icon_normal.webp",
    "Skutlass": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SwordCutlassfish_icon_normal.webp",
    "Leafan": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PandaGirl_icon_normal.webp",
    "Dynamoff": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderFluffyBird_icon_normal.webp",
    "Prunelia": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlueberryFairy_icon_normal.webp",
    "Broncherry": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SakuraSaurus_icon_normal.webp",
    "Solmora": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingSunfish_icon_normal.webp",
    "Blazehowl": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Manticore_icon_normal.webp",
    "Tropicaw": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RedFlowerBird_icon_normal.webp",
    "Mammorest": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassMammoth_icon_normal.webp",
    "Turtacle Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_TentacleTurtle_Ground_icon_normal.webp",
    "Nitemary Botan": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostRabbit_Grass_icon_normal.webp",
    "Incineram Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Baphomet_Dark_icon_normal.webp",
    "Quivern Botan": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SkyDragon_Grass_icon_normal.webp",
    "Loupmoon Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Werewolf_Ice_icon_normal.webp",
    "Warsect": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HerculesBeetle_icon_normal.webp",
    "Blazehowl Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Manticore_Dark_icon_normal.webp",
    "Icelyn": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceWitch_icon_normal.webp",
    "Nyafia": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BadCatgirl_icon_normal.webp",
    "Palumba": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_TropicalOstrich_icon_normal.webp",
    "Nitemary": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostRabbit_icon_normal.webp",
    "Azurobe Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlueDragon_Ice_icon_normal.webp",
    "Quivern": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SkyDragon_icon_normal.webp",
    "Suzaku": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Suzaku_icon_normal.webp",
    "Bulldosu": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SumoDog_icon_normal.webp",
    "Wistella": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MoonChild_icon_normal.webp",
    "Gildra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MummyPal_icon_normal.webp",
    "Verdash": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassRabbitMan_icon_normal.webp",
    "Starryon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NightBlueHorse_icon_normal.webp",
    "Omascul": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MysteryMask_icon_normal.webp",
    "Helzephyr": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HadesBird_icon_normal.webp",
    "Menasting": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DarkScorpion_icon_normal.webp",
    "Pierdon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RockBeast_icon_normal.webp",
    "Polapup Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceSeal_Ground_icon_normal.webp",
    "Relaxaurus": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LazyDragon_icon_normal.webp",
    "Broncherry Aqua": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SakuraSaurus_Water_icon_normal.webp",
    "Mammorest Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassMammoth_Ice_icon_normal.webp",
    "Reptyro": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_VolcanicMonster_icon_normal.webp",
    "Ragnahawk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RedArmorBird_icon_normal.webp",
    "Cryolinx": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteTiger_icon_normal.webp",
    "Braloha": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Plesiosaur_icon_normal.webp",
    "Grizzbolt": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ElecPanda_icon_normal.webp",
    "Majex": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DarkFlameFox_icon_normal.webp",
    "Solmora Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingSunfish_Thunder_icon_normal.webp",
    "Xenogard": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteAlienDragon_icon_normal.webp",
    "Sootseer": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CandleGhost_icon_normal.webp",
    "Venusa": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SnakeGirl_icon_normal.webp",
    "Helzephyr Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HadesBird_Electric_icon_normal.webp",
    "Fenglope Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FengyunDeeper_Electric_icon_normal.webp",
    "Loomen": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LanternButler_icon_normal.webp",
    "Ghangler": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostAnglerfish_icon_normal.webp",
    "Sekhmet": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Sekhmet_icon_normal.webp",
    "Frostplume": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SnowPeafowl_icon_normal.webp",
    "Prixter Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ScorpionMan_Electric_icon_normal.webp",
    "Bushi Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Ronin_Dark_icon_normal.webp",
    "Wumpo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Yeti_icon_normal.webp",
    "Petallia Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerDoll_Fire_icon_normal.webp",
    "Lapure": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SleeveRabbit_icon_normal.webp",
    "Kitsun Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_AmaterasuWolf_Dark_icon_normal.webp",
    "Tetroise": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CubeTurtle_icon_normal.webp",
    "Splatterina": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrimGirl_icon_normal.webp",
    "Relaxaurus Lux": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LazyDragon_Electric_icon_normal.webp",
    "Mycora": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MushroomLady_icon_normal.webp",
    "Moldron": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_VolcanoDragon_icon_normal.webp",
    "Suzaku Aqua": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Suzaku_Water_icon_normal.webp",
    "Gildane": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GoldenHorse_icon_normal.webp",
    "Ghangler Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostAnglerfish_Fire_icon_normal.webp",
    "Whalaska": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceNarwhal_icon_normal.webp",
    "Sibelyx Primo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteMoth_Neutral_icon_normal.webp",
    "Menasting Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DarkScorpion_Ground_icon_normal.webp",
    "Warsect Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_HerculesBeetle_Ground_icon_normal.webp",
    "Bellanoir": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NightLady_icon_normal.webp",
    "Wumpo Botan": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Yeti_Grass_icon_normal.webp",
    "Reptyro Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_VolcanicMonster_Ice_icon_normal.webp",
    "Jormuntide": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Umihebi_icon_normal.webp",
    "Beakon Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderBird_Ice_icon_normal.webp",
    "Celesdir": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteDeer_icon_normal.webp",
    "Silvegis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteShieldDragon_icon_normal.webp",
    "Shadowbeak": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackGriffon_icon_normal.webp",
    "Univolt Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Kirin_Ice_icon_normal.webp",
    "Roujay": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThiefBird_icon_normal.webp",
    "Dupin": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ClownRabbit_icon_normal.webp",
    "Dualith": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassGolem_icon_normal.webp",
    "Faleris": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Horus_icon_normal.webp",
    "Astegon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackMetalDragon_icon_normal.webp",
    "Anubis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Anubis_icon_normal.webp",
    "Cryolinx Terra": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteTiger_Ground_icon_normal.webp",
    "Pierdon Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_RockBeast_Ice_icon_normal.webp",
    "Faleris Aqua": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Horus_Water_icon_normal.webp",
    "Elgrove Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassMinotaur_Ice_icon_normal.webp",
    "Starryon Primo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NightBlueHorse_Neutral_icon_normal.webp",
    "Azurmane": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlueThunderHorse_icon_normal.webp",
    "Blazamut": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingBahamut_icon_normal.webp",
    "Xenolord": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DarkMechaDragon_icon_normal.webp",
    "Flaracle": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FoxExorcist_icon_normal.webp",
    "Moldron Cryst": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_VolcanoDragon_Ice_icon_normal.webp",
    "Whalaska Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceNarwhal_Fire_icon_normal.webp",
    "Selyne": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MoonQueen_icon_normal.webp",
    "Eidrolon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostDragon_icon_normal.webp",
    "Renjishi": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KabukiMan_icon_normal.webp",
    "Solenne": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_MonochromeQueen_icon_normal.webp",
    "Celesdir Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WhiteDeer_Dark_icon_normal.webp",
    "Knocklem": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WingGolem_icon_normal.webp",
    "Dualith Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GrassGolem_Dark_icon_normal.webp",
    "Lyleen": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LilyQueen_icon_normal.webp",
    "Ophydia": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LotusDragon_icon_normal.webp",
    "Lyleen Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LilyQueen_Dark_icon_normal.webp",
    "Knocklem Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WingGolem_Fire_icon_normal.webp",
    "Tetroise Primo": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_CubeTurtle_Neutral_icon_normal.webp",
    "Necromus": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlackCentaur_icon_normal.webp",
    "Paladius": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SaintCentaur_icon_normal.webp",
    "Jormuntide Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Umihebi_Fire_icon_normal.webp",
    "Neptilius": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_PoseidonOrca_icon_normal.webp",
    "Frostallion": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceHorse_icon_normal.webp",
    "Eidrolon Ignis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_GhostDragon_Fire_icon_normal.webp",
    "Bellanoir Libero": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_NightLady_Dark_icon_normal.webp",
    "Orserk": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_ThunderDragonMan_icon_normal.webp",
    "Frostallion Noct": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_IceHorse_Dark_icon_normal.webp",
    "Blazamut Ryu": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingBahamut_Dragon_icon_normal.webp",
    "Hartalis": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_LegendDeer_icon_normal.webp",
    "Silvance": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_Mothman_icon_normal.webp",
    "Jetragon": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_JetDragon_icon_normal.webp",
    "Dandilord": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_FlowerPrince_icon_normal.webp",
    "Bastigor": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_SnowTigerBeastman_icon_normal.webp",
    "Shaolong": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_BlueSkyDragon_icon_normal.webp",
    "Aegidron": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_DomeArmorDragon_icon_normal.webp",
    "Panthalus": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_KingWhale_icon_normal.webp",
    "Astralym": "https://cdn.paldb.cc/image/Pal/Texture/PalIcon/Normal/T_WorldTreeDragon_icon_normal.webp",
}

MINECRAFT_ICON_URLS = {
    name: f"https://mc-api.bisai.dev/v1/mobs/{name.lower().replace(' ', '_')}/image.png"
    for name, _description in MINECRAFT_ENTITIES
}


_VALID_MINECRAFT_MOBS = {
    "Creeper", "Enderman", "Ender Dragon", "Wither", "Warden",
    "Wither Skeleton", "Skeleton", "Zombie", "Drowned", "Husk", "Stray",
    "Bogged", "Phantom", "Blaze", "Ghast", "Magma Cube", "Slime", "Witch",
    "Evoker", "Pillager", "Vindicator", "Ravager", "Guardian", "Elder Guardian",
    "Shulker", "Silverfish", "Endermite", "Piglin", "Piglin Brute", "Hoglin",
    "Zoglin", "Villager", "Iron Golem", "Snow Golem", "Axolotl", "Allay",
    "Sniffer", "Skeleton Horse", "Zombie Villager",
}
MINECRAFT_ICON_URLS = {
    name: url for name, url in MINECRAFT_ICON_URLS.items()
    if name in _VALID_MINECRAFT_MOBS
}

ALLOWED_GALLERY_HOSTS = {"cdn.paldb.cc", "mc-api.bisai.dev"}


# Extra palettes are added to the existing theme dictionaries so existing
# projects, theme switching, and Design Studio all use the same saved format.
_EXTRA_THEMES = {
    "Dracula": (
        {"background":"#282A36","surface":"#343746","button":"#44475A","row":"#343746","tile":"#303341","border":"#555A70","text":"#F8F8F2","muted":"#B8B9C8","accent":"#BD93F9","tier_text":"#191A21"},
        {"background":"#F3F1F8","surface":"#FFFFFF","button":"#E8E2F2","row":"#FFFFFF","tile":"#FBFAFD","border":"#D9D2E7","text":"#282433","muted":"#746D82","accent":"#7650B8","tier_text":"#191A21"},
    ),
    "Catppuccin Mocha": (
        {"background":"#1E1E2E","surface":"#29293D","button":"#393953","row":"#29293D","tile":"#242438","border":"#484866","text":"#CDD6F4","muted":"#A6ADC8","accent":"#CBA6F7","tier_text":"#181825"},
        {"background":"#EFF1F7","surface":"#FFFFFF","button":"#E2E5F0","row":"#FFFFFF","tile":"#F7F8FC","border":"#D3D8E8","text":"#35384B","muted":"#747A91","accent":"#8065B8","tier_text":"#181825"},
    ),
    "Nord": (
        {"background":"#2E3440","surface":"#3B4252","button":"#434C5E","row":"#3B4252","tile":"#343D4A","border":"#596579","text":"#ECEFF4","muted":"#B5C0D0","accent":"#88C0D0","tier_text":"#242A33"},
        {"background":"#ECEFF4","surface":"#FFFFFF","button":"#E1E7EF","row":"#FFFFFF","tile":"#F8FAFC","border":"#CAD3E0","text":"#2E3440","muted":"#687589","accent":"#447D91","tier_text":"#242A33"},
    ),
    "Cyberpunk": (
        {"background":"#100C1D","surface":"#1C1530","button":"#2A1D43","row":"#211735","tile":"#181128","border":"#51346F","text":"#F7F0FF","muted":"#B7A7CE","accent":"#FF4FD8","tier_text":"#130D20"},
        {"background":"#F7EFFB","surface":"#FFFFFF","button":"#F0DDF2","row":"#FFFFFF","tile":"#FCF7FF","border":"#E4C9E9","text":"#291B35","muted":"#806B8B","accent":"#B52A9B","tier_text":"#130D20"},
    ),
    "Ocean": (
        {"background":"#0C1824","surface":"#132638","button":"#1B354B","row":"#153044","tile":"#10283A","border":"#28516A","text":"#E5F4FF","muted":"#9CB9CB","accent":"#39BFE7","tier_text":"#081923"},
        {"background":"#EDF7FB","surface":"#FFFFFF","button":"#DFEEF5","row":"#FFFFFF","tile":"#F7FBFD","border":"#C9E0EA","text":"#183242","muted":"#617E8D","accent":"#1686A8","tier_text":"#081923"},
    ),
    "Forest": (
        {"background":"#111B17","surface":"#1B2A22","button":"#294034","row":"#21352A","tile":"#192A21","border":"#3C5948","text":"#E8F5EB","muted":"#A5BDAA","accent":"#7DDB9A","tier_text":"#102017"},
        {"background":"#EFF7F0","surface":"#FFFFFF","button":"#E0EEE2","row":"#FFFFFF","tile":"#F7FCF8","border":"#C9DECE","text":"#1E3325","muted":"#667E6C","accent":"#328B50","tier_text":"#102017"},
    ),
    "Rose Pine": (
        {"background":"#191724","surface":"#26233A","button":"#393552","row":"#2A273F","tile":"#211F32","border":"#4A4667","text":"#E0DEF4","muted":"#B2AEC7","accent":"#EBBCBA","tier_text":"#191724"},
        {"background":"#F5F0F2","surface":"#FFFFFF","button":"#EDE3E8","row":"#FFFFFF","tile":"#FCF8FA","border":"#E1D4DC","text":"#403744","muted":"#827482","accent":"#B56F79","tier_text":"#191724"},
    ),
}
for _theme_name, (_dark_palette, _light_palette) in _EXTRA_THEMES.items():
    DARK_PALETTES.setdefault(_theme_name, dict(_dark_palette))
    LIGHT_PALETTES.setdefault(_theme_name, dict(_light_palette))

SUPPORTED_EMOJI_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
MAX_EMOJI_BYTES = 12 * 1024 * 1024
MAX_GALLERY_BYTES = 2_000_000


def _tp_valid_image_payload(payload):
    """Reject HTML/challenge/error responses before they poison the thumbnail cache."""
    if not payload or len(payload) > MAX_GALLERY_BYTES:
        return False
    signature_ok = (
        payload.startswith(b"\x89PNG\r\n\x1a\n")
        or payload.startswith((b"GIF87a", b"GIF89a"))
        or payload.startswith(b"\xff\xd8\xff")
        or payload.startswith(b"BM")
        or (payload.startswith(b"RIFF") and payload[8:12] == b"WEBP")
    )
    if not signature_ok:
        return False
    image = QImage.fromData(payload)
    return not image.isNull() and image.width() > 0 and image.height() > 0


def _tp_emoji_folder(window):
    base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
    root = Path(base) if base else Path.home() / ".tierpop"
    folder = root / "custom_emojis"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _tp_safe_emoji_name(value):
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", Path(str(value)).stem).strip("_-")
    return (stem[:48] or "custom_emoji")


def _tp_unique_emoji_path(folder, name, suffix):
    base = _tp_safe_emoji_name(name)
    candidate = folder / f"{base}{suffix.lower()}"
    number = 2
    while candidate.exists():
        candidate = folder / f"{base}_{number}{suffix.lower()}"
        number += 1
    return candidate


def _tp_refresh_emojis(window):
    grid = getattr(window, "_tp_emoji_grid", None)
    if grid is None:
        return
    while grid.count():
        item = grid.takeAt(0)
        widget = item.widget()
        if widget:
            widget.deleteLater()
    folder = _tp_emoji_folder(window)
    query = str(window._tp_emoji_search.text() if hasattr(window, "_tp_emoji_search") else "").casefold().strip()
    files = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EMOJI_SUFFIXES]
    files.sort(key=lambda p: p.name.casefold())
    matches = [p for p in files if query in p.stem.casefold()]
    window._tp_emoji_count.setText(f"{len(matches)} custom emoji(s) · Stored on this device")
    for index, path in enumerate(matches):
        card = QFrame()
        card.setObjectName("tpCharacterCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)
        card_layout.setSpacing(8)
        preview = QLabel()
        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview.setFixedSize(112, 112)
        preview.setStyleSheet("background:#111827; border:1px solid #3a455d; border-radius:14px;")
        reader = QImageReader(str(path))
        reader.setAutoTransform(True)
        reader.setScaledSize(QSize(104, 104))
        image = reader.read()
        if not image.isNull():
            preview.setPixmap(QPixmap.fromImage(image).scaled(
                104, 104, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            preview.setText("Image error")
        card_layout.addWidget(preview, 0, Qt.AlignmentFlag.AlignCenter)
        name = QLabel(path.stem.replace("_", " "))
        name.setObjectName("tpCharacterName")
        name.setWordWrap(True)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(name)
        add = _make_button("＋ Add to board", lambda checked=False, p=path: _tp_add_emoji_to_board(window, p), True)
        card_layout.addWidget(add)
        remove = _make_button("Remove from shelf", lambda checked=False, p=path: _tp_remove_emoji(window, p))
        card_layout.addWidget(remove)
        grid.addWidget(card, index // 4, index % 4)


def _tp_import_emojis(window):
    paths, _ = QFileDialog.getOpenFileNames(
        window, "Import custom emoji images", str(Path.home()),
        "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif)",
    )
    if not paths:
        return
    folder = _tp_emoji_folder(window)
    imported = 0
    errors = []
    for source_text in paths:
        source = Path(source_text)
        try:
            if source.suffix.lower() not in SUPPORTED_EMOJI_SUFFIXES:
                raise ValueError("Unsupported image format")
            if not source.is_file() or source.stat().st_size > MAX_EMOJI_BYTES:
                raise ValueError("File is missing or larger than 12 MB")
            reader = QImageReader(str(source))
            reader.setAutoTransform(True)
            reader.setScaledSize(QSize(32, 32))
            image = reader.read()
            if image.isNull():
                raise ValueError("The image could not be decoded")
            destination = _tp_unique_emoji_path(folder, source.stem, source.suffix)
            shutil.copy2(source, destination)
            imported += 1
        except (OSError, ValueError) as exc:
            errors.append(f"{source.name}: {exc}")
    _tp_refresh_emojis(window)
    if imported:
        window.statusBar().showMessage(f"Imported {imported} custom emoji image(s).", 4500)
    if errors:
        QMessageBox.warning(window, "Some emojis were skipped", "\n".join(errors[:8]))


def _tp_create_emoji(window):
    name, ok = QInputDialog.getText(window, "Create a custom emoji", "Emoji name:")
    if not ok or not name.strip():
        return
    glyph, ok = QInputDialog.getText(window, "Create a custom emoji", "Emoji or short text to draw (for example 🔥, ✨ or GG):")
    if not ok or not glyph.strip():
        return
    glyph = glyph.strip()
    if len(glyph) > 12:
        QMessageBox.information(window, "Text too long", "Use twelve characters or fewer.")
        return
    folder = _tp_emoji_folder(window)
    destination = _tp_unique_emoji_path(folder, name, ".png")
    canvas = QPixmap(256, 256)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    font = QFont("Segoe UI Emoji")
    font.setPixelSize(150 if len(glyph) <= 2 else 82)
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor("#FFFFFF"))
    painter.drawText(canvas.rect(), Qt.AlignmentFlag.AlignCenter, glyph)
    painter.end()
    if not canvas.save(str(destination), "PNG"):
        QMessageBox.warning(window, "Could not create emoji", "TierPOP could not save the emoji image.")
        return
    _tp_refresh_emojis(window)
    window.statusBar().showMessage(f"Created custom emoji: {destination.stem}", 4500)


def _tp_add_emoji_to_board(window, path):
    before = set(window.items)
    window.add_image_paths([str(path)], "unranked")
    created = [item_id for item_id in window.items if item_id not in before]
    if created:
        _set_page(window, "board")
        window.statusBar().showMessage(f"Added {path.stem} to Unranked.", 3500)


def _tp_remove_emoji(window, path):
    answer = QMessageBox.question(
        window, "Remove custom emoji",
        f"Remove '{path.name}' from your custom emoji shelf? Existing board items are not affected.",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    if answer != QMessageBox.StandardButton.Yes:
        return
    try:
        path.unlink(missing_ok=True)
    except OSError as exc:
        QMessageBox.warning(window, "Could not remove emoji", str(exc))
    _tp_refresh_emojis(window)


def _build_emoji_studio(window):
    page, layout = _make_scroll_page()
    _page_header(
        layout, "Personal asset collection", "Emoji Studio",
        "Build your own emoji shelf. Import PNG, WEBP or GIF images, create emoji art from text, then add them straight to your tier list.",
    )
    tools = QHBoxLayout()
    tools.addWidget(_make_button("＋ Import emoji images", lambda: _tp_import_emojis(window), True))
    tools.addWidget(_make_button("✦ Create from text", lambda: _tp_create_emoji(window)))
    tools.addWidget(_make_button("↻ Refresh", lambda: _tp_refresh_emojis(window)))
    tools.addStretch(1)
    layout.addLayout(tools)
    window._tp_emoji_search = QLineEdit()
    window._tp_emoji_search.setObjectName("tpSearch")
    window._tp_emoji_search.setPlaceholderText("Search your emojis…")
    window._tp_emoji_search.textChanged.connect(lambda _value: _tp_refresh_emojis(window))
    layout.addWidget(window._tp_emoji_search)
    window._tp_emoji_count = QLabel("Your custom emoji shelf is empty.")
    window._tp_emoji_count.setObjectName("tpMuted")
    layout.addWidget(window._tp_emoji_count)
    host = QWidget()
    window._tp_emoji_grid = QGridLayout(host)
    window._tp_emoji_grid.setContentsMargins(0, 0, 0, 0)
    window._tp_emoji_grid.setHorizontalSpacing(12)
    window._tp_emoji_grid.setVerticalSpacing(12)
    layout.addWidget(host)
    layout.addStretch(1)
    window._tp_emoji_folder = _tp_emoji_folder(window)
    _tp_refresh_emojis(window)
    return page




class GalleryThumbnailReceiver(QObject):
    """GUI-thread receiver for thumbnail bytes and progress updates."""

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.window = window

    @Slot(str, object, int)
    def image_ready(self, image_key, payload, generation):
        if generation != getattr(self.window, "_tp_collection_generation", 0):
            return
        if payload:
            _tp_show_thumbnail(self.window, image_key, payload)
            return
        label = getattr(self.window, "_tp_thumbnail_labels", {}).get(image_key)
        if label is not None:
            label.setPixmap(QPixmap())
            label.setText("No preview")
            label.setToolTip("The image source did not return a usable image. Check your connection, then retry.")
            self.window._tp_thumbnail_failures = getattr(self.window, "_tp_thumbnail_failures", 0) + 1
            retry = getattr(self.window, "_tp_retry_gallery_button", None)
            if retry is not None:
                retry.setVisible(True)

    @Slot(int, int, int)
    def progress_updated(self, done, total, generation):
        if generation != getattr(self.window, "_tp_collection_generation", 0):
            return
        labels = getattr(self.window, "_tp_thumbnail_labels", {})
        failures = getattr(self.window, "_tp_thumbnail_failures", 0)
        suffix = f" · {failures} unavailable" if failures else ""
        self.window._tp_collection_count.setText(
            f"{len(labels)} characters · Loading artwork {done}/{total}{suffix}"
            if done < total else f"{len(labels)} characters · Artwork checked{suffix}"
        )


class GalleryThumbnailLoader(QObject):
    """Fetch only approved public thumbnail hosts, off the GUI thread."""

    imageReady = Signal(str, object, int)
    progress = Signal(int, int, int)
    finished = Signal()

    def __init__(self, jobs, cache_dir: Path, generation=0, parent=None):
        super().__init__(parent)
        self.jobs = dict(jobs)
        self.cache_dir = cache_dir
        self.generation = int(generation)

    def _fetch_one(self, item):
        key, url = item
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_GALLERY_HOSTS:
            return key, b""
        safe_key = hashlib.sha256((key + "|" + url).encode("utf-8")).hexdigest()
        cache_file = self.cache_dir / f"{safe_key}.thumbnail"
        try:
            if cache_file.is_file():
                cached = cache_file.read_bytes()
                if _tp_valid_image_payload(cached):
                    return key, cached
                # Old releases could cache HTML/error bodies as if they were
                # images. Delete those bad entries and make a fresh request.
                cache_file.unlink(missing_ok=True)

            headers = {
                "User-Agent": "TierPOP/0.8.0 (desktop character gallery)",
                "Accept": "image/avif,image/webp,image/png,image/jpeg,image/*;q=0.9,*/*;q=0.5",
            }
            if parsed.hostname == "cdn.paldb.cc":
                headers["Referer"] = "https://paldb.gg/"
                headers["Origin"] = "https://paldb.gg"
            else:
                headers["Referer"] = "https://mc-api.bisai.dev/"
                headers["Origin"] = "https://mc-api.bisai.dev"
            request = urllib.request.Request(url, headers=headers)

            payload = b""
            for attempt in range(2):
                try:
                    with urllib.request.urlopen(request, timeout=14) as response:
                        final_url = urlparse(response.geturl())
                        if final_url.scheme != "https" or final_url.hostname not in ALLOWED_GALLERY_HOSTS:
                            return key, b""
                        payload = response.read(MAX_GALLERY_BYTES + 1)
                    if _tp_valid_image_payload(payload):
                        break
                    payload = b""
                except (OSError, urllib.error.URLError, urllib.error.HTTPError):
                    payload = b""
                if attempt == 0:
                    time.sleep(0.35)

            if not payload:
                return key, b""

            # Only validated image bytes are cached; replace atomically.
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            temporary = cache_file.with_suffix(".part")
            temporary.write_bytes(payload)
            temporary.replace(cache_file)
            return key, payload
        except Exception:
            try:
                cache_file.unlink(missing_ok=True)
            except OSError:
                pass
            return key, b""

    @Slot()
    def run(self):
        total = len(self.jobs)
        done = 0
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(self._fetch_one, item) for item in self.jobs.items()]
            for future in as_completed(futures):
                try:
                    key, payload = future.result()
                except Exception:
                    key, payload = "", b""
                if key:
                    # Emit failures too; blank cards now get a visible status.
                    self.imageReady.emit(key, payload, self.generation)
                done += 1
                self.progress.emit(done, total, self.generation)
        self.finished.emit()


REDESIGN_QSS = r"""
/* TierPOP desktop system — dark */
QMainWindow { background: #17191d; }
QFrame#tpSidebar { background: #202329; border-right: 1px solid #34383f; }
QLabel#tpLogo { color: #f4f3ef; font-size: 19pt; font-weight: 800; }
QLabel#tpLogoSub { color: #8d929b; font-size: 8pt; letter-spacing: 1px; }
QLabel#tpEyebrow { color: #9ca3af; font-size: 8pt; font-weight: 750; letter-spacing: 1.2px; }
QLabel#tpHero { color: #f4f3ef; font-size: 23pt; font-weight: 750; }
QLabel#tpSubhero { color: #a7abb2; font-size: 10pt; }
QLabel#tpGroupLabel { color: #7f858e; font-size: 8pt; font-weight: 750; letter-spacing: 1px; }
QPushButton#tpNav { text-align: left; padding: 9px 11px; border: 1px solid transparent; border-radius: 7px; background: transparent; color: #b7bbc2; font-weight: 600; min-height: 21px; }
QPushButton#tpNav:hover { background: #2b3038; color: #f4f3ef; }
QPushButton#tpNav:checked { background: #353947; border: 1px solid #4a5060; color: #ffffff; }
QFrame#tpFeatureCard, QFrame#tpSurface, QFrame#tpListRow, QFrame#tpQuickStart { background: #22262c; border: 1px solid #373c45; border-radius: 9px; }
QFrame#tpListRow:hover { background: #282d34; border-color: #565d68; }
QFrame#tpQuickStart { background: #252a32; border-color: #414854; }
QLabel#tpCardTitle { color: #f1f0ec; font-size: 12pt; font-weight: 700; }
QLabel#tpCardText { color: #a5aab2; font-size: 9pt; }
QLabel#tpCollectionMark { background: #343a43; color: #e2ddcc; border-radius: 7px; font-size: 10pt; font-weight: 800; }
QLabel#tpCharacterPlaceholder { background: #343a43; color: #e2ddcc; border: 1px solid #4b525d; border-radius: 7px; font-size: 23pt; font-weight: 700; }
QFrame#tpSidebarFooter { background: #1b1e23; border: 1px solid #363c45; border-radius: 8px; }
QFrame#tpSidebarDivider { color: #363c45; }
QFrame#tpCharacterCard { background: #22262c; border: 1px solid #383e47; border-radius: 8px; }
QFrame#tpCharacterCard:hover { background: #282d34; border-color: #666d78; }
QLabel#tpCharacterName { color: #f0efeb; font-weight: 700; }
QLabel#tpCharacterKind { color: #9298a2; font-size: 8pt; }
QLabel#tpMuted { color: #9298a2; }
QLabel#tpSection { color: #e9e8e4; font-size: 12pt; font-weight: 700; }
QLabel#tpMeta { color: #a1a6af; font-size: 8pt; }
QLabel#tpCount { color: #bfc3ca; background: #30353e; border: 1px solid #444a55; border-radius: 5px; padding: 4px 7px; font-size: 8pt; }
QPushButton#tpPrimary { background: #d0c5a5; color: #24231f; border: 1px solid #ded4b8; font-weight: 750; padding: 8px 13px; border-radius: 7px; min-height: 19px; }
QPushButton#tpPrimary:hover { background: #ded3b4; }
QPushButton#tpPrimary:pressed { background: #c3b795; }
QPushButton#tpSecondary { background: #30353d; color: #e6e6e2; border: 1px solid #454b55; font-weight: 650; padding: 7px 12px; border-radius: 7px; min-height: 19px; }
QPushButton#tpSecondary:hover { background: #3a404a; border-color: #626a76; }
QPushButton#tpSecondary:pressed { background: #292e35; }
QLineEdit#tpSearch, QComboBox#tpControl, QSpinBox#tpControl { background: #1b1e23; color: #efeee9; border: 1px solid #424852; border-radius: 7px; padding: 7px 9px; min-height: 20px; selection-background-color: #a79a76; }
QLineEdit#tpSearch:focus, QComboBox#tpControl:focus, QSpinBox#tpControl:focus { border: 1px solid #b6aa88; }
QComboBox#tpControl::drop-down { border: 0; width: 22px; }
QSlider#tpZoom::groove:horizontal { height: 5px; background: #454b54; border-radius: 2px; }
QSlider#tpZoom::handle:horizontal { background: #d0c5a5; border: 1px solid #f2ead5; width: 13px; margin: -5px 0; border-radius: 7px; }
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #4b515b; border-radius: 4px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #666e7a; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QToolTip { background: #292d34; color: #f2f1ec; border: 1px solid #4b515b; padding: 5px 7px; }
QFrame#dropZone[tpDropHover="true"], QFrame#tray[tpDropHover="true"] { background: rgba(208,197,165,28); border: 2px dashed #c9bc98; border-radius: 8px; }
QFrame#tile[tpDragging="true"] { border: 2px solid #e0d4b4; }
QFrame#tile[tpDropping="true"] { border: 2px solid #c9bc98; }
"""

LIGHT_REDESIGN_QSS = r"""
/* TierPOP desktop system — light */
QMainWindow { background: #f1f2f3; }
QFrame#tpSidebar { background: #e8e9eb; border-right: 1px solid #d4d6d9; }
QLabel#tpLogo { color: #24272b; font-size: 19pt; font-weight: 800; }
QLabel#tpLogoSub { color: #777e87; font-size: 8pt; letter-spacing: 1px; }
QLabel#tpEyebrow { color: #737a83; font-size: 8pt; font-weight: 750; letter-spacing: 1.2px; }
QLabel#tpHero { color: #202328; font-size: 23pt; font-weight: 750; }
QLabel#tpSubhero { color: #646b74; font-size: 10pt; }
QLabel#tpGroupLabel { color: #858b93; font-size: 8pt; font-weight: 750; letter-spacing: 1px; }
QPushButton#tpNav { text-align: left; padding: 9px 11px; border: 1px solid transparent; border-radius: 7px; background: transparent; color: #505761; font-weight: 600; min-height: 21px; }
QPushButton#tpNav:hover { background: #dcdee1; color: #202328; }
QPushButton#tpNav:checked { background: #d8d8df; border: 1px solid #c5c6ce; color: #24252b; }
QFrame#tpFeatureCard, QFrame#tpSurface, QFrame#tpListRow, QFrame#tpQuickStart { background: #ffffff; border: 1px solid #d7d9dc; border-radius: 9px; }
QFrame#tpListRow:hover { background: #f7f7f7; border-color: #bfc3c9; }
QFrame#tpQuickStart { background: #f8f8f6; border-color: #d4d5d2; }
QLabel#tpCardTitle { color: #25282d; font-size: 12pt; font-weight: 700; }
QLabel#tpCardText { color: #626a74; font-size: 9pt; }
QLabel#tpCollectionMark { background: #e7e8e9; color: #40464e; border-radius: 7px; font-size: 10pt; font-weight: 800; }
QLabel#tpCharacterPlaceholder { background: #eceef0; color: #565c65; border: 1px solid #d5d8dc; border-radius: 7px; font-size: 23pt; font-weight: 700; }
QFrame#tpSidebarFooter { background: #e1e3e5; border: 1px solid #d0d3d6; border-radius: 8px; }
QFrame#tpSidebarDivider { color: #d2d5d8; }
QFrame#tpCharacterCard { background: #ffffff; border: 1px solid #d8dade; border-radius: 8px; }
QFrame#tpCharacterCard:hover { background: #fafafa; border-color: #b9bec6; }
QLabel#tpCharacterName { color: #25282d; font-weight: 700; }
QLabel#tpCharacterKind { color: #737a83; font-size: 8pt; }
QLabel#tpMuted { color: #737a83; }
QLabel#tpSection { color: #292c31; font-size: 12pt; font-weight: 700; }
QLabel#tpMeta { color: #737a83; font-size: 8pt; }
QLabel#tpCount { color: #545b64; background: #eceef0; border: 1px solid #d5d8dc; border-radius: 5px; padding: 4px 7px; font-size: 8pt; }
QPushButton#tpPrimary { background: #4c4b57; color: #ffffff; border: 1px solid #4c4b57; font-weight: 750; padding: 8px 13px; border-radius: 7px; min-height: 19px; }
QPushButton#tpPrimary:hover { background: #393943; }
QPushButton#tpPrimary:pressed { background: #2d2d35; }
QPushButton#tpSecondary { background: #f1f2f3; color: #292d32; border: 1px solid #d1d4d8; font-weight: 650; padding: 7px 12px; border-radius: 7px; min-height: 19px; }
QPushButton#tpSecondary:hover { background: #e5e7e9; border-color: #b9bec5; }
QPushButton#tpSecondary:pressed { background: #dfe1e3; }
QLineEdit#tpSearch, QComboBox#tpControl, QSpinBox#tpControl { background: #ffffff; color: #25282d; border: 1px solid #d1d4d8; border-radius: 7px; padding: 7px 9px; min-height: 20px; selection-background-color: #bdbbc7; }
QLineEdit#tpSearch:focus, QComboBox#tpControl:focus, QSpinBox#tpControl:focus { border: 1px solid #777486; }
QComboBox#tpControl::drop-down { border: 0; width: 22px; }
QSlider#tpZoom::groove:horizontal { height: 5px; background: #d3d6da; border-radius: 2px; }
QSlider#tpZoom::handle:horizontal { background: #56545f; border: 1px solid #ffffff; width: 13px; margin: -5px 0; border-radius: 7px; }
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #c3c7cc; border-radius: 4px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #a8adb4; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QToolTip { background: #ffffff; color: #25282d; border: 1px solid #d0d3d7; padding: 5px 7px; }
QFrame#dropZone[tpDropHover="true"], QFrame#tray[tpDropHover="true"] { background: rgba(86,84,95,18); border: 2px dashed #777486; border-radius: 8px; }
QFrame#tile[tpDragging="true"] { border: 2px solid #777486; }
QFrame#tile[tpDropping="true"] { border: 2px solid #777486; }
"""

def normalize_scale(value) -> float:
    try:
        scale = float(value)
    except (TypeError, ValueError):
        scale = 1.0
    return max(0.65, min(1.60, scale))


def _make_scroll_page():
    page = QWidget()
    page.setObjectName("tpPage")
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(0)
    scroll = QScrollArea()
    scroll.setObjectName("tpPageScroll")
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    body = QWidget()
    body.setObjectName("tpPageBody")
    layout = QVBoxLayout(body)
    layout.setContentsMargins(34, 28, 38, 34)
    layout.setSpacing(18)
    scroll.setWidget(body)
    outer.addWidget(scroll)
    return page, layout


def _heading(title, subtitle=""):
    block = QWidget()
    layout = QVBoxLayout(block)
    layout.setContentsMargins(0, 0, 0, 5)
    layout.setSpacing(5)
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
    label = QLabel(str(text).upper())
    label.setObjectName("tpEyebrow")
    return label


def _make_button(text, callback, primary=False, compact=False):
    button = QPushButton(text)
    button.setObjectName("tpPrimary" if primary else "tpSecondary")
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setMinimumHeight(30 if compact else 35)
    button.clicked.connect(callback)
    return button


def _add_shadow(widget, blur=28, y=8):
    # Kept for compatibility with older helper calls; the current UI uses
    # borders and spacing instead of decorative drop shadows.
    return None


def _section_title(title, detail=""):
    row = QWidget()
    layout = QHBoxLayout(row)
    layout.setContentsMargins(0, 4, 0, 2)
    layout.setSpacing(8)
    heading = QLabel(title)
    heading.setObjectName("tpSection")
    layout.addWidget(heading)
    if detail:
        sub = QLabel(detail)
        sub.setObjectName("tpMeta")
        layout.addWidget(sub)
    layout.addStretch(1)
    return row


def _collection_row(window, key, title, description, count, marker):
    row = QFrame()
    row.setObjectName("tpListRow")
    row_layout = QHBoxLayout(row)
    row_layout.setContentsMargins(14, 12, 14, 12)
    row_layout.setSpacing(14)
    mark = QLabel(marker)
    mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
    mark.setFixedSize(40, 40)
    mark.setObjectName("tpCollectionMark")
    row_layout.addWidget(mark)
    text_col = QVBoxLayout()
    text_col.setSpacing(3)
    name = QLabel(title)
    name.setObjectName("tpCardTitle")
    desc = QLabel(description)
    desc.setObjectName("tpCardText")
    desc.setWordWrap(True)
    text_col.addWidget(name)
    text_col.addWidget(desc)
    row_layout.addLayout(text_col, 1)
    count_label = QLabel(count)
    count_label.setObjectName("tpCount")
    row_layout.addWidget(count_label)
    browse = _make_button("Browse", lambda k=key: _tp_open_collection(window, k), False, True)
    browse.setMinimumWidth(88)
    row_layout.addWidget(browse)
    return row


def _build_home(window):
    page, layout = _make_scroll_page()

    top = QHBoxLayout()
    titles = QVBoxLayout()
    titles.setSpacing(4)
    titles.addWidget(_eyebrow("Workspace"))
    titles.addWidget(_heading("Home", "Start a ranking or open a project you already have."))
    top.addLayout(titles, 1)
    top.addWidget(_make_button("Open project…", window.open_project, False))
    window._tp_home_update_button = _make_button("Check for updates", lambda: window.update_manager.check_now(), False, True)
    top.addWidget(window._tp_home_update_button)
    top.addWidget(_make_button("＋  New board", lambda: _tp_new_board(window), True))
    layout.addLayout(top)

    quick = QFrame()
    quick.setObjectName("tpQuickStart")
    quick_layout = QHBoxLayout(quick)
    quick_layout.setContentsMargins(18, 15, 18, 15)
    quick_layout.setSpacing(16)
    copy = QVBoxLayout()
    copy.setSpacing(3)
    lead = QLabel("Start with a blank board")
    lead.setObjectName("tpCardTitle")
    note = QLabel("Build your own tiers and add images or text when you're ready.")
    note.setObjectName("tpCardText")
    note.setWordWrap(True)
    copy.addWidget(lead)
    copy.addWidget(note)
    quick_layout.addLayout(copy, 1)
    quick_layout.addWidget(_make_button("Create blank board", lambda: _tp_new_board(window), True))
    layout.addWidget(quick)

    layout.addWidget(_section_title("Starter collections", "Open a pack and add the items you want to rank."))
    layout.addWidget(_collection_row(
        window, "minecraft", "Minecraft", "Mobs, bosses and familiar characters.", "50+ items", "MC"
    ))
    layout.addWidget(_collection_row(
        window, "palworld", "Palworld", "Browse the full Pal collection.", "288 Pals", "PW"
    ))
    layout.addWidget(_collection_row(
        window, "games", "Game characters", "A mixed collection of characters from popular games.", "Starter pack", "GC"
    ))

    footer = QHBoxLayout()
    footer.addWidget(QLabel("Need a hand?"))
    help_text = QLabel("The Quick Guide covers the editor, keyboard shortcuts and exporting.")
    help_text.setObjectName("tpMuted")
    footer.addWidget(help_text, 1)
    footer.addWidget(_make_button("Open guide", lambda: _set_page(window, "guide"), False, True))
    layout.addLayout(footer)
    layout.addStretch(1)
    return page


def _build_sidebar(window):
    sidebar = QFrame()
    sidebar.setObjectName("tpSidebar")
    sidebar.setFixedWidth(214)
    layout = QVBoxLayout(sidebar)
    layout.setContentsMargins(14, 18, 14, 14)
    layout.setSpacing(5)

    logo = QLabel("TierPOP")
    logo.setObjectName("tpLogo")
    layout.addWidget(logo)
    sub = QLabel("DESKTOP TIER LIST EDITOR")
    sub.setObjectName("tpLogoSub")
    layout.addWidget(sub)

    divider = QFrame()
    divider.setFrameShape(QFrame.Shape.HLine)
    divider.setObjectName("tpSidebarDivider")
    layout.addWidget(divider)
    layout.addSpacing(10)

    group = QLabel("WORKSPACE")
    group.setObjectName("tpGroupLabel")
    layout.addWidget(group)
    nav_items = [
        ("home", "⌂   Home"),
        ("board", "▦   Editor"),
        ("design", "◫   Design Studio"),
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

    explore = QLabel("COLLECTIONS")
    explore.setObjectName("tpGroupLabel")
    layout.addSpacing(14)
    layout.addWidget(explore)
    for key, label in [
        ("library", "▤   POP Library"),
        ("guide", "?   Quick Guide"),
    ]:
        button = QPushButton(label)
        button.setObjectName("tpNav")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda checked=False, target=key: _set_page(window, target))
        layout.addWidget(button)
        window._tp_nav_buttons[key] = button

    layout.addStretch(1)
    footer = QFrame()
    footer.setObjectName("tpSidebarFooter")
    footer_layout = QVBoxLayout(footer)
    footer_layout.setContentsMargins(10, 10, 10, 10)
    footer_layout.setSpacing(7)
    update_button = QPushButton("↻  Check for updates")
    update_button.setObjectName("tpNav")
    update_button.setCursor(Qt.CursorShape.PointingHandCursor)
    update_button.setToolTip("Check GitHub for the latest TierPOP release")
    update_button.clicked.connect(lambda checked=False: window.update_manager.check_now())
    window._tp_update_button = update_button
    footer_layout.addWidget(update_button)
    footer_note = QLabel("Projects are stored on this device.")
    footer_note.setObjectName("tpMeta")
    footer_note.setWordWrap(True)
    footer_layout.addWidget(footer_note)
    layout.addWidget(footer)
    return sidebar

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
    actions.addWidget(_make_button("✿ Custom emojis", lambda: _set_page(window, "emojis")))
    window._tp_home_update_button = _make_button("↻ Check for updates", lambda: window.update_manager.check_now())
    actions.addWidget(window._tp_home_update_button)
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

    # The redesigned app hides the original menu bar. Keep the updater's
    # manual action visible here as well as on Home so it never disappears
    # behind the hidden Help menu.
    update_button = QPushButton("↻   Check for updates")
    update_button.setObjectName("tpNav")
    update_button.setCursor(Qt.CursorShape.PointingHandCursor)
    update_button.setToolTip("Check GitHub for the latest TierPOP release")
    update_button.clicked.connect(
        lambda checked=False: window.update_manager.check_now()
    )
    window._tp_update_button = update_button
    layout.addSpacing(12)
    layout.addWidget(update_button)

    layout.addStretch(1)
    badge = QLabel("MADE FOR VERY IMPORTANT RANKINGS")
    badge.setObjectName("tpLogoSub")
    badge.setWordWrap(True)
    layout.addWidget(badge)
    return sidebar


def _build_library(window):
    page, layout = _make_scroll_page()
    _page_header(
        layout, "Collections", "POP Library",
        "Browse a starter pack, add a whole collection, or bring in images from your computer.",
    )
    layout.addWidget(_section_title("Starter packs"))
    layout.addWidget(_collection_row(
        window, "minecraft", "Minecraft", "Mobs, bosses and familiar characters.", "50+ items", "MC"
    ))
    layout.addWidget(_collection_row(
        window, "palworld", "Palworld", "Browse the full Pal collection.", "288 Pals", "PW"
    ))
    layout.addWidget(_collection_row(
        window, "games", "Game characters", "A mixed collection of familiar game characters.", "Starter pack", "GC"
    ))

    layout.addSpacing(8)
    own = QFrame()
    own.setObjectName("tpSurface")
    own_l = QHBoxLayout(own)
    own_l.setContentsMargins(16, 14, 16, 14)
    own_l.setSpacing(12)
    own_txt = QVBoxLayout()
    own_txt.setSpacing(3)
    own_txt.addWidget(QLabel("Your own images"))
    sub = QLabel("Choose pictures from your computer and add them to an empty or existing board.")
    sub.setObjectName("tpMuted")
    sub.setWordWrap(True)
    own_txt.addWidget(sub)
    own_l.addLayout(own_txt, 1)
    own_l.addWidget(_make_button("Import images…", lambda: _tp_import_images(window), True))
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
    window._tp_collection_scroll = page.findChild(QScrollArea)
    window._tp_thumbnail_debounce = QTimer(window)
    window._tp_thumbnail_debounce.setSingleShot(True)
    window._tp_thumbnail_debounce.setInterval(140)
    window._tp_thumbnail_debounce.timeout.connect(lambda: _tp_start_thumbnail_loader(window))
    if window._tp_collection_scroll is not None:
        window._tp_collection_scroll.verticalScrollBar().valueChanged.connect(
            lambda _value: window._tp_thumbnail_debounce.start()
        )

    top = QHBoxLayout()
    back = _make_button("←  POP Library", lambda: _set_page(window, "library"), False, True)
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
    window._tp_collection_search.setPlaceholderText("Search by name…")
    window._tp_collection_search.setClearButtonEnabled(True)
    window._tp_collection_search.textChanged.connect(
        lambda value: _tp_render_collection(window, value)
    )
    tools.addWidget(window._tp_collection_search, 1)
    window._tp_add_all_button = _make_button(
        "Add entire pack to board", lambda: _tp_add_collection(window), True
    )
    tools.addWidget(window._tp_add_all_button)
    layout.addLayout(tools)

    status_row = QHBoxLayout()
    window._tp_collection_count = QLabel("")
    window._tp_collection_count.setObjectName("tpMuted")
    status_row.addWidget(window._tp_collection_count, 1)
    window._tp_retry_gallery_button = _make_button(
        "Retry failed images", lambda: _tp_start_thumbnail_loader(window), False, True
    )
    window._tp_retry_gallery_button.setVisible(False)
    status_row.addWidget(window._tp_retry_gallery_button)
    layout.addLayout(status_row)

    window._tp_collection_credit = QLabel("")
    window._tp_collection_credit.setObjectName("tpMuted")
    window._tp_collection_credit.setOpenExternalLinks(True)
    layout.addWidget(window._tp_collection_credit)

    window._tp_thumbnail_labels = {}
    window._tp_thumbnail_thread = None
    window._tp_collection_generation = 0
    grid_host = QWidget()
    window._tp_collection_grid = QGridLayout(grid_host)
    window._tp_collection_grid.setContentsMargins(0, 0, 0, 0)
    window._tp_collection_grid.setHorizontalSpacing(12)
    window._tp_collection_grid.setVerticalSpacing(12)
    layout.addWidget(grid_host)
    window._tp_collection_empty = QLabel("No characters match that search.")
    window._tp_collection_empty.setObjectName("tpMuted")
    window._tp_collection_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window._tp_collection_empty.setMinimumHeight(100)
    layout.addWidget(window._tp_collection_empty)
    window._tp_collection_empty.hide()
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
            'Vanilla mob renders: <a href="https://mc-api.bisai.dev">mc-api</a> · '
            'Free, cached 3D mob images; not an official Mojang or Microsoft service.'
        )
    else:
        window._tp_collection_credit.setText("Artwork links open Google Images in your browser.")
    window._tp_collection_search.clear()
    _tp_render_collection(window, "")
    _set_page(window, "collection")


def _tp_render_collection(window, query=""):
    window._tp_collection_generation = getattr(window, "_tp_collection_generation", 0) + 1
    window._tp_thumbnail_failures = 0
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
    window._tp_collection_count.setText(
        f"{len(matches)} characters" + (" · loading artwork" if matches else "")
    )
    retry_button = getattr(window, "_tp_retry_gallery_button", None)
    if retry_button is not None:
        retry_button.setVisible(False)
    empty = getattr(window, "_tp_collection_empty", None)
    if empty is not None:
        empty.setVisible(not matches)

    scroll = getattr(window, "_tp_collection_scroll", None)
    viewport_width = scroll.viewport().width() if scroll is not None else 900
    columns = max(2, min(5, int(max(420, viewport_width) // 205)))

    for index, (name, kind) in enumerate(matches):
        card = QFrame()
        card.setObjectName("tpCharacterCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(10, 10, 10, 10)
        card_layout.setSpacing(6)

        picture = QLabel(name[:1].upper())
        picture.setAlignment(Qt.AlignmentFlag.AlignCenter)
        picture.setFixedSize(88, 88)
        picture.setObjectName("tpCharacterPlaceholder")
        picture.setScaledContents(False)
        card_layout.addWidget(picture, 0, Qt.AlignmentFlag.AlignCenter)
        image_key = f"{getattr(window, '_tp_collection_key', 'minecraft')}:{name}"
        window._tp_thumbnail_labels[image_key] = picture

        name_label = QLabel(name)
        name_label.setObjectName("tpCharacterName")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setWordWrap(True)
        card_layout.addWidget(name_label)
        kind_label = QLabel(kind)
        kind_label.setObjectName("tpCharacterKind")
        kind_label.setWordWrap(True)
        kind_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(kind_label)
        actions = QHBoxLayout()
        actions.setSpacing(6)
        actions.addWidget(_make_button("Add", lambda checked=False, n=name: _tp_add_character(window, n), True, True))
        actions.addWidget(_make_button("Find art", lambda checked=False, n=name: _tp_find_art(window, n), False, True))
        card_layout.addLayout(actions)
        grid.addWidget(card, index // columns, index % columns)

    QTimer.singleShot(0, lambda: _tp_start_thumbnail_loader(window))

def _tp_thumbnail_jobs(window):
    key = getattr(window, "_tp_collection_key", "minecraft")
    if key == "palworld":
        source = PALWORLD_ICON_URLS
    elif key == "minecraft":
        source = MINECRAFT_ICON_URLS
    else:
        return {}

    scroll = getattr(window, "_tp_collection_scroll", None)
    if scroll is None:
        return {}
    viewport = scroll.viewport()
    # Only download thumbnails that are currently on screen (plus a small
    # prefetch margin). Scrolling asks for the next visible batch.
    visible = viewport.rect().adjusted(0, -130, 0, 130)
    jobs = {}
    for name, url in source.items():
        image_key = f"{key}:{name}"
        label = window._tp_thumbnail_labels.get(image_key)
        if label is None:
            continue
        if label.pixmap() is not None and not label.pixmap().isNull():
            continue
        position = label.mapTo(viewport, QPoint(0, 0))
        if visible.intersects(QRect(position, label.size())):
            jobs[image_key] = url
    return jobs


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
    worker = GalleryThumbnailLoader(jobs, cache_dir, getattr(window, "_tp_collection_generation", 0))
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
    _page_header(
        layout, "Appearance", "Design Studio",
        "Adjust the editor to suit the way you work. Changes apply to the current and future boards.",
    )
    card = QFrame()
    card.setObjectName("tpSurface")
    form = QGridLayout(card)
    form.setContentsMargins(18, 18, 18, 18)
    form.setHorizontalSpacing(22)
    form.setVerticalSpacing(12)

    def label(text):
        item = QLabel(text)
        item.setObjectName("tpSection")
        return item

    window._tp_theme_combo = QComboBox()
    window._tp_theme_combo.setObjectName("tpControl")
    window._tp_theme_combo.addItems(["Dark", "Light"])
    window._tp_theme_combo.setCurrentText(
        "Light" if getattr(window, "_current_theme", "dark") == "light" else "Dark"
    )
    window._tp_preset_combo = QComboBox()
    window._tp_preset_combo.setObjectName("tpControl")
    window._tp_preset_combo.addItems(list(DARK_PALETTES.keys()))
    current_preset = window._design_config.get("preset", "Claude warm")
    window._tp_preset_combo.setCurrentText(
        current_preset if current_preset in DARK_PALETTES else "Claude warm"
    )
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

    divider = QFrame()
    divider.setFrameShape(QFrame.Shape.HLine)
    form.addWidget(divider, 6, 0, 1, 2)

    preview = QFrame()
    preview.setObjectName("tpListRow")
    preview.setMinimumHeight(74)
    p_layout = QHBoxLayout(preview)
    p_layout.setContentsMargins(14, 10, 14, 10)
    swatch = QLabel("S")
    swatch.setAlignment(Qt.AlignmentFlag.AlignCenter)
    swatch.setFixedSize(36, 36)
    swatch.setStyleSheet("background:#b7b18f; color:#282720; border-radius:6px; font-size:16pt; font-weight:800;")
    p_layout.addWidget(swatch)
    preview_text = QLabel("Sample tier row")
    preview_text.setObjectName("tpCardTitle")
    p_layout.addWidget(preview_text, 1)
    preview_meta = QLabel("Preview")
    preview_meta.setObjectName("tpMeta")
    p_layout.addWidget(preview_meta)
    form.addWidget(preview, 7, 0, 1, 2)

    apply_button = _make_button("Apply changes", lambda: _tp_apply_design(window), True)
    reset_button = _make_button("Reset defaults", lambda: _tp_reset_design_controls(window), False)
    form.addWidget(apply_button, 8, 0)
    form.addWidget(reset_button, 8, 1)
    layout.addWidget(card)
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
    _page_header(
        layout, "Help", "Quick Guide",
        "The essentials for building, sorting and exporting a tier list.",
    )
    layout.addWidget(_guide_card(
        "↻", "Check for updates",
        "Use Check for updates in the left sidebar or on Home to check GitHub Releases. TierPOP also checks automatically when an update is due."
    ))
    steps = [
        ("01", "Start a board", "Choose New board for an empty list, or open a starter pack from POP Library."),
        ("02", "Add items", "Use Add images, add text, paste an image, or drag files from File Explorer into Unranked."),
        ("03", "Create tiers", "Add a tier, rename its label, change its color, and move tiers with the arrow controls."),
        ("04", "Rank items", "Drag tiles into a tier. Ctrl-click selects multiple items; Shift-click selects a range. Right-click for item actions."),
        ("05", "Adjust tile size", "Use the size control above the board, or hold Ctrl while scrolling over the editor."),
        ("06", "Change appearance", "Open Design Studio to change the interface theme, palette, font, image fit, corners and borders."),
        ("07", "Save and export", "Save an editable .tierpop project, save a reusable template, or export the finished board as PNG."),
        ("08", "Undo mistakes", "Use Undo and Redo, or Ctrl+Z and Ctrl+Y. Ctrl+S saves, Ctrl+O opens, Ctrl+A selects all."),
    ]
    for number, title, body in steps:
        layout.addWidget(_guide_card(number, title, body))
    layout.addWidget(_make_button("Open editor", lambda: _set_page(window, "board"), True), 0, Qt.AlignmentFlag.AlignLeft)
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
        app = QApplication.instance()
        if app:
            self.set_theme(getattr(self, "_current_theme", "dark"), persist=False)
        _set_page(self, "home", animate=False)

    def set_theme(self, theme, persist=True):
        result = old_set_theme(self, theme, persist)
        app = QApplication.instance()
        if app:
            if app.property("_tierpop_base_stylesheet") is None:
                app.setProperty("_tierpop_base_stylesheet", app.styleSheet())
            base = str(app.property("_tierpop_base_stylesheet") or "")
            overlay = LIGHT_REDESIGN_QSS if str(theme).lower() == "light" else REDESIGN_QSS
            app.setStyleSheet((base + "\n" + overlay).strip())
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

    # Register the personal Emoji Studio after the main in-app navigation exists.
    base_build_ui_with_emoji = window_cls._build_ui
    def build_ui_with_emoji(self):
        base_build_ui_with_emoji(self)
        emoji_page = _build_emoji_studio(self)
        self._tp_pages["emojis"] = emoji_page
        self._tp_stack.addWidget(emoji_page)
        nav = QPushButton("✿   Emoji Studio")
        nav.setObjectName("tpNav")
        nav.setCheckable(True)
        nav.setCursor(Qt.CursorShape.PointingHandCursor)
        nav.clicked.connect(lambda checked=False: _set_page(self, "emojis"))
        self._tp_nav_buttons["emojis"] = nav
        guide = self._tp_nav_buttons.get("guide")
        nav_layout = guide.parentWidget().layout() if guide is not None else None
        if nav_layout is not None:
            nav_layout.insertWidget(nav_layout.indexOf(guide) + 1, nav)
        else:
            self._tp_nav_buttons.pop("emojis", None)
    window_cls._build_ui = build_ui_with_emoji

