"""Windows ECN scratch placement, scoped to this Python process."""

import os
from pathlib import Path
import tempfile
from time import sleep

STAGING = Path(r"D:\ECN-staging")


class Scratch(tempfile.TemporaryDirectory):
    """Allow Windows to release the working directory of a just-exited child."""

    def cleanup(self):
        for attempt in range(6):
            try:
                super().cleanup()
                return
            except PermissionError as exc:
                if getattr(exc, "winerror", None) not in (5, 32) or attempt == 5:
                    raise
                sleep(0.05 * (attempt + 1))


def use_staging():
    root = STAGING
    if not root.is_dir() or root.resolve() != root:
        raise ValueError("missing or redirected ECN staging directory")
    tempfile.tempdir = str(root)
    os.environ["TEMP"] = os.environ["TMP"] = str(root)
    os.environ["MPLCONFIGDIR"] = str(root / "mpl")
