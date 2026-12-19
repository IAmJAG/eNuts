# ==================================================================================
# .test/conftest.py — pytest configuration for KG Recorder tests
# ==================================================================================
import sys
from pathlib import Path

# Ensure eNuts src takes priority over sibling repo src dirs
# that shadow jAGFx and other eNuts packages via .pth-installed editable installs.
eNuts_src = str(Path(__file__).resolve().parent.parent / "src")

# Remove sibling repo src paths that shadow eNuts packages
sibling_markers = ("fluxCore\\src", "fluxCore/src", "jAGFx\\src", "jAGFx/src")
sys.path[:] = [
    p for p in sys.path
    if not any(m in p.replace("/", "\\") for m in sibling_markers)
    or "eNuts\\src" in p.replace("/", "\\")
]

# Insert eNuts src at front if not already present
if eNuts_src not in sys.path:
    sys.path.insert(0, eNuts_src)
