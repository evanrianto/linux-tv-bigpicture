"""Reads and checks the settings file."""

import os
import re
import shutil
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).parent
DEFAULT = HERE / "default.toml"
ICONS = HERE / "web" / "icons"

COLOR = re.compile(r"#[0-9a-fA-F]{6}")
KEY = re.compile(r"[A-Za-z0-9_]+(\+[A-Za-z0-9_]+)*")


class SettingsError(Exception):
    """The settings file has a mistake. The message is shown on Home."""


@dataclass(frozen=True)
class Service:
    id: str
    name: str
    url: str = ""
    command: tuple = ()
    color: str = "#333333"
    text: str = "#ffffff"
    icon: str = ""
    on_home: str = "pause"

    @property
    def keeps_playing(self):
        return self.on_home == "keep"


@dataclass(frozen=True)
class Settings:
    services: tuple = ()
    home_keys: tuple = ("Super_L", "XF86HomePage")
    text_size: float = 1.0
    scale: object = "auto"
    browser: str = ""
    browser_args: tuple = field(default=())


def config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "linux-tv" / "settings.toml"


def data_dir():
    base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "linux-tv"


def ensure_config():
    """Give the user their own copy to edit, never overwriting one that exists."""
    path = config_path()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DEFAULT, path)
    return path


def load(path):
    try:
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        raise SettingsError(f"The settings file has a typing mistake: {e}") from e
    except (OSError, UnicodeDecodeError) as e:
        raise SettingsError(f"The settings file can't be read: {e}") from e
    return parse(data)


def parse(data):
    known = {"home_keys", "text_size", "scale", "browser", "browser_args", "service"}
    _no_strangers(data, known, "the settings file")

    keys = _strings(data.get("home_keys", list(Settings.home_keys)), "home_keys")
    if not keys:
        raise SettingsError("home_keys needs at least one key, or you couldn't return Home.")
    for key in keys:
        # these end up in the window manager's config, so nothing but key names may pass
        if not KEY.fullmatch(key):
            raise SettingsError(f'home_keys has "{key}", which isn\'t a key name.')

    scale = data.get("scale", "auto")
    if scale != "auto":
        scale = _number(scale, "scale", 0.5, 4)

    blocks = data.get("service", [])
    if not isinstance(blocks, list) or not all(isinstance(b, dict) for b in blocks):
        raise SettingsError("Each service needs its own [[service]] block.")
    services, seen = [], set()
    for block in blocks:
        hidden, service = _service(block)
        if service.id in seen:
            raise SettingsError(f'There are two services called "{service.name}".')
        seen.add(service.id)
        if not hidden:
            services.append(service)

    return Settings(
        services=tuple(services),
        home_keys=keys,
        text_size=_number(data.get("text_size", 1.0), "text_size", 0.5, 2),
        scale=scale,
        browser=_string(data.get("browser", ""), "browser"),
        browser_args=_strings(data.get("browser_args", []), "browser_args"),
    )


def _service(block):
    name = _string(block.get("name", ""), "name").strip()
    if not name:
        raise SettingsError("A service has no name.")
    where = f'"{name}"'
    _no_strangers(block, {"name", "url", "command", "color", "text", "icon", "on_home", "hidden"}, where)

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower().replace("+", " plus ")).strip("-")
    if not slug:
        # names written in other scripts still need a stable id for their folder
        slug = "service-" + name.encode("utf-8").hex()[:32]

    url = _string(block.get("url", ""), f"url of {where}")
    command = _strings(block.get("command", []), f"command of {where}")
    if bool(url) == bool(command):
        raise SettingsError(f"{where} needs either a url or a command.")
    if url and not re.match(r"https?://[^\s/]", url):
        raise SettingsError(f"The url of {where} must start with https://")

    colors = {}
    for key, fallback in (("color", Service.color), ("text", Service.text)):
        colors[key] = _string(block.get(key, fallback), f"{key} of {where}")
        if not COLOR.fullmatch(colors[key]):
            raise SettingsError(f'The {key} of {where} must look like "#1db954".')

    icon = _string(block.get("icon", ""), f"icon of {where}")
    if icon.startswith(("/", "~")):
        icon = os.path.expanduser(icon)
        if not os.path.isfile(icon):
            raise SettingsError(f"The icon of {where} isn't at {icon}")
    elif icon and not (re.fullmatch(r"[a-z0-9]+", icon) and (ICONS / f"{icon}.svg").is_file()):
        raise SettingsError(f'{where} uses "{icon}", which isn\'t a built-in icon.')

    on_home = block.get("on_home", "pause")
    if on_home not in ("pause", "keep"):
        raise SettingsError(f'on_home of {where} must be "pause" or "keep".')
    hidden = block.get("hidden", False)
    if not isinstance(hidden, bool):
        raise SettingsError(f"hidden of {where} must be true or false.")

    return hidden, Service(id=slug, name=name, url=url, command=command, icon=icon, on_home=on_home, **colors)


def _no_strangers(data, known, where):
    for key in data:
        if key not in known:
            raise SettingsError(f'"{key}" in {where} isn\'t a setting.')


def _string(value, name):
    if not isinstance(value, str):
        raise SettingsError(f"{name} must be text in quotes.")
    return value


def _strings(value, name):
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise SettingsError(f'{name} must be a list, such as ["one", "two"].')
    return tuple(value)


def _number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise SettingsError(f"{name} must be a number from {low} to {high}.")
    return float(value)
