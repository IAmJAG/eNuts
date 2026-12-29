# ==================================================================================
from pathlib import Path
from typing import Optional

# ==================================================================================
from PySide6.QtCore import QMargins
from PySide6.QtWidgets import QBoxLayout, QFrame, QGroupBox, QWidget

# ==================================================================================
DATA_ROOT = Path("D:/WS/dataLab")
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
MANIFEST_SCHEMA_PATH = "assets/schema/lordnine.manifest.schema.json"
SUPPORTED_IMAGE_EXTENSIONS = set(IMAGE_EXTENSIONS)
ANNOTATION_PREFIXES = ("rgn.", "rgn-", "rgn_")
IMAGE_KEY_FMT = "{:07d}"
MODEL_KEY_FMT = "Models"

# DEFAULTS
DEF_ROW_MARGINS: QMargins = QMargins(4, 0, 0, 0)
DEF_LAYOUT_SPACING: int = 4

PTH_DATASET: Path = Path("assets/dataset")
ROW_HEIGHT: int = 60

# ==================================================================================
