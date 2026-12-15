"""Load and validate a site.yaml file."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import re
import yaml

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
THEMES = ["aurora", "minimal", "bazaar"]
_HOURS_RE = re.compile(r"^(closed|\d{1,2}:\d{2}-\d{1,2}:\d{2}(,\s*\d{1,2}:\d{2}-\d{1,2}:\d{2})*)$")
_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


class ConfigError(ValueError):
    """Raised with a list of human-readable problems."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("\n".join(f"  - {p}" for p in problems))


@dataclass
class Site:
    data: dict
    root: Path
    languages: list[str] = field(default_factory=list)

    @property
    def default_lang(self) -> str:
        return self.languages[0]

    def t(self, value, lang: str):
        """Pick the translation of a {fa: .., en: ..} value, or return plain values as-is."""
        if isinstance(value, dict) and any(k in value for k in self.languages):
            return value.get(lang) or value.get(self.default_lang) or next(iter(value.values()))
        return value


def load(path: str | Path) -> Site:
    path = Path(path)
    if path.is_dir():
        path = path / "site.yaml"
    if not path.exists():
        raise ConfigError([f"{path} not found. Run `sitesaz init` first."])
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise ConfigError([f"YAML syntax error: {e}"]) from None
    problems = validate(data)
    if problems:
        raise ConfigError(problems)
    langs = data.get("languages") or ["en"]
    return Site(data=data, root=path.parent, languages=langs)


def validate(data: dict) -> list[str]:
    p: list[str] = []
    if not isinstance(data, dict):
        return ["site.yaml must be a mapping"]
    biz = data.get("business")
    if not isinstance(biz, dict):
        p.append("`business` section is required")
        biz = {}
    if not biz.get("name"):
        p.append("`business.name` is required")
    langs = data.get("languages", ["en"])
    if not isinstance(langs, list) or not langs:
        p.append("`languages` must be a non-empty list, e.g. [fa, en]")
    theme = data.get("theme", "aurora")
    if theme not in THEMES:
        p.append(f"`theme` must be one of {THEMES}, got {theme!r}")
    color = data.get("brand_color")
    if color and not _COLOR_RE.match(str(color)):
        p.append(f"`brand_color` must look like #1a73e8, got {color!r}")
    url = data.get("url")
    if url and not str(url).startswith(("http://", "https://")):
        p.append("`url` must start with http:// or https://")
    hours = data.get("hours") or {}
    for day, value in hours.items():
        if day not in DAYS:
            p.append(f"`hours.{day}` is not a day; use {DAYS}")
        elif not _HOURS_RE.match(str(value).strip()):
            p.append(f"`hours.{day}` = {value!r}; use '09:00-18:00', '09:00-13:00, 16:00-21:00' or 'closed'")
    for i, s in enumerate(data.get("services") or []):
        if not isinstance(s, dict) or not s.get("title"):
            p.append(f"`services[{i}]` needs a `title`")
    for i, m in enumerate(data.get("menu") or []):
        if not isinstance(m, dict) or not m.get("name"):
            p.append(f"`menu[{i}]` needs a `name`")
    return p
