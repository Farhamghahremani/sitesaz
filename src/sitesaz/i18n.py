"""Tiny i18n layer: UI strings per language, direction and number formatting."""
from __future__ import annotations
from pathlib import Path
import yaml
from .jalali import to_fa_digits

LOCALES_DIR = Path(__file__).parent / "locales"
RTL_LANGS = {"fa", "ar", "he", "ur", "ps", "ckb"}


def load_strings(lang: str) -> dict:
    path = LOCALES_DIR / f"{lang}.yaml"
    if not path.exists():
        path = LOCALES_DIR / "en.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def direction(lang: str) -> str:
    return "rtl" if lang.split("-")[0] in RTL_LANGS else "ltr"


def localize_number(value, lang: str) -> str:
    return to_fa_digits(value) if lang.startswith("fa") else str(value)
