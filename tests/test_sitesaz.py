import datetime as dt
import json
from pathlib import Path

import pytest

from sitesaz.builder import build
from sitesaz.cli import STARTER, main
from sitesaz.config import ConfigError, load, validate
from sitesaz.jalali import format_jalali, gregorian_to_jalali, jalali_to_gregorian, to_en_digits, to_fa_digits


@pytest.mark.parametrize("g,j", [((2026, 12, 15), (1405, 9, 24)), ((2025, 3, 21), (1404, 1, 1)),
                                 ((2000, 2, 29), (1378, 12, 10)), ((1979, 2, 11), (1357, 11, 22))])
def test_jalali_roundtrip(g, j):
    assert gregorian_to_jalali(*g) == j
    assert jalali_to_gregorian(*j) == g


def test_digits():
    assert to_fa_digits("2026") == "۲۰۲۶"
    assert to_en_digits("۱۴۰۵") == "1405"
    assert format_jalali(dt.date(2026, 12, 15)) == "۲۴ آذر ۱۴۰۵"


def test_validate_catches_errors():
    problems = validate({"business": {}, "theme": "nope", "brand_color": "red",
                         "hours": {"mon": "9 to 5", "xyz": "closed"}})
    joined = "\n".join(problems)
    for needle in ["business.name", "theme", "brand_color", "hours.mon", "hours.xyz"]:
        assert needle in joined


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError):
        load(tmp_path)


@pytest.fixture
def site_dir(tmp_path):
    (tmp_path / "site.yaml").write_text(STARTER.format(repo="x/y"), encoding="utf-8")
    return tmp_path


def test_build_bilingual(site_dir, tmp_path):
    out = tmp_path / "dist"
    pages = build(load(site_dir), out)
    assert len(pages) == 2
    fa = (out / "index.html").read_text(encoding="utf-8")
    en = (out / "en" / "index.html").read_text(encoding="utf-8")
    assert 'dir="rtl"' in fa and 'lang="fa"' in fa
    assert 'dir="ltr"' in en and "Sample Café" in en
    assert "۸۵,۰۰۰" in fa  # Persian digits in prices
    assert (out / "sitemap.xml").exists() and (out / "robots.txt").exists()
    manifest = json.loads((out / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["dir"] == "rtl"


def test_json_ld(site_dir, tmp_path):
    build(load(site_dir), tmp_path / "d")
    html = (tmp_path / "d" / "en" / "index.html").read_text(encoding="utf-8")
    blob = html.split('<script type="application/ld+json">')[1].split("</script>")[0]
    data = json.loads(blob)
    assert data["@type"] == "CafeOrCoffeeShop"
    assert any(s["dayOfWeek"] == "Thursday" and s["closes"] == "23:00" for s in data["openingHoursSpecification"])


@pytest.mark.parametrize("theme", ["aurora", "minimal", "bazaar"])
def test_every_theme_builds(site_dir, tmp_path, theme):
    site = load(site_dir)
    site.data["theme"] = theme
    build(site, tmp_path / theme)
    assert (tmp_path / theme / "assets" / "style.css").stat().st_size > 1000


def test_cli_init_and_build(tmp_path, capsys):
    main(["init", str(tmp_path)])
    main(["build", str(tmp_path), "-o", str(tmp_path / "out")])
    assert "Built 2 page(s)" in capsys.readouterr().out
