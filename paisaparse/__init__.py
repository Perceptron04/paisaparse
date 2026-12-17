"""PaisaParse: multilingual Indian bank/UPI SMS -> structured JSON."""
import os

# Transformers would otherwise fetch Triton kernels for Qwen3.5, which do not exist on Windows.
os.environ.setdefault("USE_HUB_KERNELS", "NO")


def _load_env() -> None:
    """Read KEY=value lines from .env (git-ignored). Real environment variables win."""
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.strip().partition("=")
            if sep and value.strip() and not key.startswith("#"):
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


_load_env()
# New Kaggle tokens (KGAT...) are rejected as a legacy key; Kaggle expects them in KAGGLE_API_TOKEN.
if os.environ.get("KAGGLE_KEY", "").startswith("KGAT"):
    os.environ.setdefault("KAGGLE_API_TOKEN", os.environ.pop("KAGGLE_KEY"))
