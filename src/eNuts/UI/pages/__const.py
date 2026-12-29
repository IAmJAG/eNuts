# ==================================================================================
from pathlib import Path

# ==================================================================================
DATA_ROOT = Path("D:/WS/dataLab")
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
MANIFEST_SCHEMA_PATH = "assets/schema/lordnine.manifest.schema.json"
SUPPORTED_IMAGE_EXTENSIONS = set(IMAGE_EXTENSIONS)
ANNOTATION_PREFIXES = ("rgn.", "rgn-", "rgn_")
IMAGE_KEY_FMT = "{:07d}"
MODEL_KEY_FMT = "Models"

ROW_HEIGHT: int = 60
# ==================================================================================
