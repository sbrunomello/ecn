"""Private E01 evaluation package."""

import sys

if sys.platform == "win32":
    from .storage import use_staging

    use_staging()
