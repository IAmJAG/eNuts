# ==================================================================================
class DatasetBuilderError(Exception):
    """Raised for any dataset builder processing failure."""

# ==================================================================================
class ManifestError(DatasetBuilderError):
    """Raised when manifest validation fails."""
