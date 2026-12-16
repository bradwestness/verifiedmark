"""Module entrypoint for `python3 -m verifiedmark`."""

from __future__ import annotations

from verifiedmark.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
