# ==================================================================================
from io import BytesIO
from pathlib import Path

# ==================================================================================
import numpy as np

# ==================================================================================
from PIL import Image, UnidentifiedImageError
from skimage.metrics import structural_similarity as ssim

# ==================================================================================
from ..types.typeCheck import isPathLike

# ==================================================================================
PNG_MODE: str = "RGBA"
# ==================================================================================

def toPNG(src: Path | str, mode: str = None) -> Image.Image:
    if isinstance(src, str):
        if not isPathLike(src):
            raise ValueError("Invalid src, expecting a Path or path like string")

        src: Path = Path(src)
    
    src = src.resolve()
    try:
        with Image.open(src) as img:
            img.load()
            fmt = (img.format or "").upper()
            mode = mode if mode is not None else PNG_MODE
            converted = img.convert(mode)

            if fmt == "PNG": return converted

            buf = BytesIO()
            converted.save(buf, format="PNG")
            buf.seek(0)
            with Image.open(buf) as pngImg:
                pngImg.load()
                return pngImg.convert(mode)
            
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(f"Not a valid image file: {src}") from exc


def compareImage(imgA: Image.Image, imgB: Image.Image) -> float:    
    if imgA.size != imgB.size:
        imgB = imgB.resize(imgA.size, Image.Resampling.BILINEAR)

    arrA = np.asarray(imgA, dtype=np.float32)
    arrB = np.asarray(imgB, dtype=np.float32)
    
    score = ssim(arrA, arrB, channel_axis=-1, data_range=255.0)
    return round(max(0.0, min(1.0, float(score))) * 100.0, 2)