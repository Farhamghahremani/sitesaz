"""Render a Site into a folder of static files."""
from __future__ import annotations
import html
import shutil
from pathlib import Path
from jinja2 import ChoiceLoader, Environment, FileSystemLoader, select_autoescape

from . import __version__, seo
from .config import DAYS, Site
from .i18n import direction, load_strings, localize_number
from .jalali import format_jalali

THEMES_DIR = Path(__file__).parent / "themes"


def _env(theme: str) -> Environment:
    loader = ChoiceLoader([FileSystemLoader(THEMES_DIR / theme), FileSystemLoader(THEMES_DIR / "_shared")])
    env = Environment(loader=loader, autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)
    return env


def _icon_svg(letter: str, color: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            f'<rect width="100" height="100" rx="22" fill="{color}"/>'
            f'<text x="50" y="66" font-size="52" text-anchor="middle" fill="#fff" '
            f'font-family="system-ui,sans-serif" font-weight="700">{html.escape(letter)}</text></svg>')


def page_path(site: Site, lang: str) -> str:
    return "index.html" if lang == site.default_lang else f"{lang}/index.html"


def build(site: Site, out_dir: str | Path = "dist", base_url: str | None = None) -> list[Path]:
    out = Path(out_dir)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    d = site.data
    theme = d.get("theme", "aurora")
    color = d.get("brand_color", "#0f766e")
    base_url = base_url or d.get("url")
    env = _env(theme)
    tpl = env.get_template("page.html")
    css = (THEMES_DIR / "_shared" / "base.css").read_text(encoding="utf-8") + "\n" + \
          (THEMES_DIR / theme / "theme.css").read_text(encoding="utf-8")
    (out / "assets").mkdir()
    (out / "assets" / "style.css").write_text(css, encoding="utf-8")
    shutil.copy(THEMES_DIR / "_shared" / "site.js", out / "assets" / "site.js")
    name0 = str(site.t(d["business"]["name"], site.default_lang))
    (out / "icon.svg").write_text(_icon_svg(name0[:1].upper(), color), encoding="utf-8")

    media = site.root / "media"
    if media.is_dir():
        shutil.copytree(media, out / "media")

    written: list[Path] = []
    for lang in site.languages:
        strings = load_strings(lang)
        rel = page_path(site, lang)
        prefix = "../" if "/" in rel else ""
        t = lambda v, _l=lang: site.t(v, _l)  # noqa: E731
        hours = []
        for i, day in enumerate(DAYS):
            raw = str((d.get("hours") or {}).get(day, "")).strip()
            if not raw:
                continue
            shown = strings["closed"] if raw == "closed" else raw.replace("-", " – ")
            hours.append({"key": day, "label": strings["days"][i], "value": localize_number(shown, lang),
                          "raw": raw})
        alternates = [{"lang": l, "href": prefix + ("" if l == site.default_lang else f"{l}/")}
                      for l in site.languages]
        other = [a for a in alternates if a["lang"] != lang]
        ctx = dict(
            site=d, lang=lang, dir=direction(lang), s=strings, t=t, num=lambda v, _l=lang: localize_number(v, _l),
            color=color, prefix=prefix, hours=hours, alternates=alternates, other_lang=other[0] if other else None,
            json_ld=seo.json_ld(site, lang), base_url=(base_url or "").rstrip("/"), page=rel,
            version=__version__, updated=format_jalali(__import__("datetime").date.today()) if lang == "fa" else
            __import__("datetime").date.today().strftime("%B %d, %Y"),
        )
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(tpl.render(**ctx), encoding="utf-8")
        written.append(target)
        if lang == site.default_lang:
            (out / "manifest.webmanifest").write_text(seo.manifest(site, lang, color), encoding="utf-8")

    (out / "robots.txt").write_text(seo.robots(base_url), encoding="utf-8")
    if base_url:
        paths = ["" if site.default_lang == l else f"{l}/" for l in site.languages]
        (out / "sitemap.xml").write_text(seo.sitemap(base_url, paths), encoding="utf-8")
    (out / "404.html").write_text(
        f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/">'
        f'<title>404</title><a href="/">{html.escape(name0)}</a>', encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return written
