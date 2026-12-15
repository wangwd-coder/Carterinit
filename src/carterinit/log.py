"""Console + file logger matching the historical log format."""
from datetime import datetime
from pathlib import Path


class Logger:
    """Writes timestamped lines to stdout and optionally to a log file."""

    def __init__(self, path=None, truncate=False):
        self._path = Path(path) if path else None
        self._file = None
        if self._path:
            mode = "w" if truncate else "a"
            self._file = self._path.open(mode, encoding="utf-8")

    def log(self, message):
        line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}"
        print(line, flush=True)
        if self._file:
            self._file.write(line + "\n")
            self._file.flush()

    def close(self):
        if self._file:
            self._file.close()
            self._file = None
