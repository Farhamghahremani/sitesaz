"""Command line interface: sitesaz init | build | serve | validate | jalali."""
from __future__ import annotations
import argparse
import datetime as dt
import functools
import http.server
import os
import sys
import threading
import time
from pathlib import Path

from . import __version__
from .builder import build
from .config import ConfigError, load, THEMES
from .jalali import format_jalali, gregorian_to_jalali, jalali_to_gregorian, to_fa_digits

STARTER = """# Sitesaz site file — docs: https://github.com/{repo}
languages: [fa, en]        # first one is the default page
theme: aurora              # aurora | minimal | bazaar
brand_color: "#0f766e"
url: https://example.com   # used for canonical links + sitemap
timezone: Asia/Tehran      # for the live "open now" badge
currency: IRT

business:
  type: CafeOrCoffeeShop   # any schema.org LocalBusiness type
  name: {{fa: کافه نمونه, en: Sample Café}}
  tagline: {{fa: بهترین قهوه محله, en: The best coffee on the block}}
  description:
    fa: یک کافه کوچک و دنج با قهوه تازه‌برشته.
    en: A small, cozy café with freshly roasted coffee.
  price_range: "$$"

services:
  - icon: "☕"
    title: {{fa: قهوه تخصصی, en: Specialty coffee}}
    text: {{fa: دان تازه هر هفته, en: Fresh beans every week}}

menu:
  - {{category: hot, category_label: {{fa: نوشیدنی گرم, en: Hot drinks}}, name: {{fa: اسپرسو, en: Espresso}}, price: "85,000"}}
  - {{category: hot, name: {{fa: لاته, en: Latte}}, price: "120,000"}}

hours:
  sat: "08:00-22:00"
  sun: "08:00-22:00"
  mon: "08:00-22:00"
  tue: "08:00-22:00"
  wed: "08:00-22:00"
  thu: "08:00-23:00"
  fri: closed

contact:
  phone: "+98 21 1234 5678"
  whatsapp: "+98 912 000 0000"
  email: hello@example.com
  address: {{fa: خیابان ولیعصر، پلاک ۱۰, en: 10 Valiasr St}}
  city: {{fa: تهران, en: Tehran}}
  country: IR
  map_url: https://www.openstreetmap.org/

social:
  instagram: https://instagram.com/example
"""


def _cmd_init(a):
    target = Path(a.dir)
    target.mkdir(parents=True, exist_ok=True)
    f = target / "site.yaml"
    if f.exists() and not a.force:
        sys.exit(f"{f} already exists (use --force to overwrite)")
    f.write_text(STARTER.format(repo="Farhamghahremani/sitesaz"), encoding="utf-8")
    (target / "media").mkdir(exist_ok=True)
    print(f"✔ Created {f}\n  Next: edit it, then run `sitesaz serve {target}`")


def _load_or_exit(path):
    try:
        return load(path)
    except ConfigError as e:
        sys.exit(f"✖ site.yaml has problems:\n{e}")


def _cmd_validate(a):
    _load_or_exit(a.dir)
    print("✔ site.yaml is valid")


def _cmd_build(a):
    site = _load_or_exit(a.dir)
    if a.theme:
        site.data["theme"] = a.theme
    t0 = time.perf_counter()
    pages = build(site, a.out, base_url=a.base_url)
    ms = (time.perf_counter() - t0) * 1000
    print(f"✔ Built {len(pages)} page(s) into {a.out}/ in {ms:.0f} ms")


def _snapshot(root: Path):
    return {p: p.stat().st_mtime for p in root.rglob("*") if p.is_file() and "dist" not in p.parts}


def _cmd_serve(a):
    root = Path(a.dir)
    _cmd_build(argparse.Namespace(dir=a.dir, out=a.out, base_url=None, theme=None))

    def watch():
        last = _snapshot(root)
        while True:
            time.sleep(1)
            cur = _snapshot(root)
            if cur != last:
                last = cur
                try:
                    build(load(a.dir), a.out)
                    print("↻ rebuilt")
                except ConfigError as e:
                    print(f"✖ {e}")

    threading.Thread(target=watch, daemon=True).start()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.abspath(a.out))
    with http.server.ThreadingHTTPServer(("127.0.0.1", a.port), handler) as httpd:
        print(f"➜ Serving on http://127.0.0.1:{a.port}  (Ctrl+C to stop, rebuilds on save)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


def _cmd_jalali(a):
    if a.date:
        parts = [int(x) for x in a.date.replace("/", "-").split("-")]
        if parts[0] < 1700:
            print("%04d-%02d-%02d" % jalali_to_gregorian(*parts))
        else:
            print(to_fa_digits("%04d/%02d/%02d" % gregorian_to_jalali(*parts)))
    else:
        print(format_jalali(dt.date.today()))


def main(argv=None):
    p = argparse.ArgumentParser(prog="sitesaz", description="Bilingual static sites for small businesses.")
    p.add_argument("--version", action="version", version=f"sitesaz {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create a starter site.yaml"); s.add_argument("dir", nargs="?", default=".")
    s.add_argument("--force", action="store_true"); s.set_defaults(fn=_cmd_init)
    s = sub.add_parser("validate", help="check site.yaml"); s.add_argument("dir", nargs="?", default=".")
    s.set_defaults(fn=_cmd_validate)
    s = sub.add_parser("build", help="render the site"); s.add_argument("dir", nargs="?", default=".")
    s.add_argument("-o", "--out", default="dist"); s.add_argument("--base-url")
    s.add_argument("--theme", choices=THEMES); s.set_defaults(fn=_cmd_build)
    s = sub.add_parser("serve", help="dev server with auto-rebuild"); s.add_argument("dir", nargs="?", default=".")
    s.add_argument("-o", "--out", default="dist"); s.add_argument("-p", "--port", type=int, default=8000)
    s.set_defaults(fn=_cmd_serve)
    s = sub.add_parser("jalali", help="convert dates (1405-09-24 or 2026-12-15)")
    s.add_argument("date", nargs="?"); s.set_defaults(fn=_cmd_jalali)

    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
