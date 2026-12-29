"""Builds the browser command lines."""

import shutil

from .settings import data_dir

CHROME = ("google-chrome-stable", "google-chrome")
CHROMIUM = ("chromium",)

FLAGS = [
    "--ozone-platform=wayland",
    "--no-first-run",
    "--no-default-browser-check",
    "--hide-crash-restore-bubble",
    # without a desktop there is no keyring to unlock, and asking for one would block the window
    "--password-store=basic",
    # a window that hasn't drawn its page yet is then dark, not a white flash. Sites with a dark look use it
    "--force-dark-mode",
]


def find(preferred=""):
    for name in ([preferred] if preferred else CHROME + CHROMIUM):
        path = shutil.which(name)
        if path:
            return path
    return None


def is_chrome(path):
    return "google-chrome" in (path or "")


def window(path, url, profile, extra=()):
    folder = data_dir() / "profiles" / profile
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    return [path, *FLAGS, f"--user-data-dir={folder}", "--kiosk", *extra, f"--app={url}"]
