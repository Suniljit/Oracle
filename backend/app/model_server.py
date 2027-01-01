"""Runs the local model with `mlx_lm server`, a child process of the back end.

It speaks the OpenAI chat API on a private port and holds the model in memory
until the back end stops, which returns all of that memory.
"""

import importlib.util
import json
import logging
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
from huggingface_hub import snapshot_download

from app.config import MAX_TOKENS, MODEL, MODEL_REVISION

_log = logging.getLogger(__name__)

_FILES = ["*.json", "*.safetensors", "*.jinja", "*.model"]


def _is_complete(path: Path) -> bool:
    """Whether every weight file is there. huggingface_hub returns the folder of
    a download that was cut short too."""
    index = path / "model.safetensors.index.json"
    if index.exists():
        weights = set(json.loads(index.read_text())["weight_map"].values())
    else:
        weights = {"model.safetensors"}
    needed = {"config.json", "tokenizer_config.json", *weights}
    return all((path / name).exists() for name in needed)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class ModelServer:
    def __init__(self) -> None:
        self.port = _free_port()
        self.state = "starting"  # starting, downloading, loading, ready or error
        self.error: str | None = None
        self._process: subprocess.Popen | None = None
        self._stopping = False
        self._lock = threading.Lock()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/v1"

    def start(self) -> None:
        """Returns at once. Downloading and loading happen in the background."""
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self) -> None:
        with self._lock:
            self._stopping = True
            process = self._process
        if process:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def check(self) -> None:
        """Notices a model process that has died since it became ready."""
        if self.state == "ready" and self._process and self._process.poll() is not None:
            self._fail("The local model stopped. Restart Oracle to load it again.")

    def _fail(self, message: str) -> None:
        self.error = message
        self.state = "error"

    def _run(self) -> None:
        if importlib.util.find_spec("mlx_lm") is None:
            self._fail("Local models need a Mac with Apple Silicon.")
            return
        try:
            path = self._download()
            self._serve(path)
        except Exception:  # noqa: BLE001 - shown in the app
            _log.exception("Couldn't start the local model")
            self._fail(
                "Couldn't start the local model. The terminal running Oracle says why."
            )

    def _download(self) -> str:
        options = {"revision": MODEL_REVISION, "allow_patterns": _FILES}
        try:
            path = snapshot_download(MODEL, local_files_only=True, **options)
            if _is_complete(Path(path)):
                return path
        except (OSError, ValueError):
            pass
        # Resumes a download that was cut short.
        self.state = "downloading"
        return snapshot_download(MODEL, **options)

    def _serve(self, path: str) -> None:
        self.state = "loading"
        command = [
            *(sys.executable, "-m", "mlx_lm", "server"),
            *("--model", path),
            *("--port", str(self.port)),
            *("--max-tokens", str(MAX_TOKENS)),
            *("--temp", "0.7"),
            # Answer directly: Gemma otherwise thinks at length first.
            *("--chat-template-args", '{"enable_thinking": false}'),
            # mlx_lm lets any web page read its answers unless told otherwise.
            *("--allowed-origins", "http://127.0.0.1"),
        ]
        with self._lock:
            if self._stopping:
                return
            self._process = subprocess.Popen(command)
        while self._process.poll() is None:
            try:
                if httpx.get(f"http://127.0.0.1:{self.port}/health").is_success:
                    self.state = "ready"
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        if not self._stopping:
            self._fail(
                "The local model stopped while loading. The terminal running "
                "Oracle says why."
            )
