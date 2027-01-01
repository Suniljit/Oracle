import os
from pathlib import Path

# Oracle runs on your own machine, so the libraries shouldn't phone home. This
# turns off Pydantic AI's daily check for a newer release.
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("ORACLE_DATA_DIR") or BACKEND_DIR / "data")

# Any MLX chat model on Hugging Face. The default is the one Scribe uses, pinned
# to the same revision so that both apps share one download.
_DEFAULT_MODEL = "mlx-community/gemma-4-E4B-it-qat-4bit"
MODEL = os.environ.get("ORACLE_MODEL") or _DEFAULT_MODEL
MODEL_REVISION = (
    "0f35c6f6d386f7f74e628bd7c6526ce531212300" if MODEL == _DEFAULT_MODEL else None
)
# The longest answer, in tokens. mlx-lm's own default of 512 cuts answers short.
MAX_TOKENS = 4096

INSTRUCTIONS = (
    "You are Oracle, a helpful assistant. Answer clearly and concisely. "
    "If you don't know something, say so."
)
