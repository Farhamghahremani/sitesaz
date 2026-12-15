<div align="center">

# 🏪 Sitesaz · سایت‌ساز

**One YAML file in, a fast bilingual website out.**
A static site generator for cafés, shops, salons and every small business,
with first-class **Persian / RTL** support next to English.

[فارسی](README.fa.md) · [Live demo](https://farhamghahremani.github.io/sitesaz/) · [Quick start](#quick-start)

![tests](https://img.shields.io/badge/tests-passing-brightgreen) ![python](https://img.shields.io/badge/python-3.10%2B-blue) ![license](https://img.shields.io/badge/license-MIT-black)

</div>

---

## Why?

Most small businesses need the same thing: a good-looking page with what they
offer, prices, opening hours, a map and a "Call us" button. They do not need a CMS,
a database or a monthly bill. Builders that exist rarely handle **right-to-left
languages, Persian digits or the Jalali calendar** properly.

Sitesaz turns a single `site.yaml` into a complete, SEO-ready static site you can
host for free anywhere (GitHub Pages, Cloudflare Pages, Netlify, any web server).

## Features

- 🌐 **Bilingual out of the box**: every field can be `{fa: …, en: …}`; one page per language with `hreflang`, a language switcher and correct `dir="rtl"`
- 🔢 **Persian-aware**: Persian digits in prices and phone numbers, Vazirmatn font, a built-in **Jalali ⇄ Gregorian** converter (no dependencies)
- 🕒 **Live "Open now" badge**: computed in the visitor's browser in the business's own timezone, supports split shifts and past-midnight hours
- 🔎 **SEO done for you**: schema.org `LocalBusiness` JSON-LD (opening hours, geo, address), Open Graph, canonical URLs, `sitemap.xml`, `robots.txt`
- 📱 **PWA-ready**: web manifest, auto-generated SVG icon, theme colour
- 🎨 **3 themes**: `aurora` (gradient), `minimal` (typographic), `bazaar` (Persian-tile pattern); automatic dark mode
- ⚡ **Tiny output**: no JS framework; one CSS file and a ~1 KB script. Builds in milliseconds
- 🧑‍💻 **Dev server** with auto-rebuild on save
- ✅ **Friendly validation**: clear error messages for wrong hours, colours, themes…
- 🚀 **GitHub Pages workflow** included

## Quick start

```bash
pip install git+https://github.com/Farhamghahremani/sitesaz
sitesaz init my-cafe          # creates my-cafe/site.yaml
sitesaz serve my-cafe         # http://127.0.0.1:8000, rebuilds on save
sitesaz build my-cafe -o dist # production build
```

## `site.yaml` at a glance

```yaml
languages: [fa, en]          # first = default page (/), others at /en/
theme: bazaar
brand_color: "#b45309"
url: https://naranj.example
timezone: Asia/Tehran

business:
  type: CafeOrCoffeeShop     # any schema.org LocalBusiness type
  name: {fa: کافه نارنج, en: Naranj Café}
  tagline: {fa: قهوه تازه و کیک خانگی, en: Fresh coffee and homemade cake}

menu:
  - {category: hot, category_label: {fa: نوشیدنی گرم, en: Hot drinks},
     name: {fa: اسپرسو, en: Espresso}, price: "85,000"}

hours:
  sat: "08:00-22:00"
  thu: "08:00-13:00, 16:00-23:30"   # split shift
  fri: closed

contact:
  phone: "+98 21 1234 5678"
  whatsapp: "+98 912 000 0000"
  map_url: https://www.openstreetmap.org/...
```

Optional sections: `services`, `menu`, `gallery` (images from a `media/` folder),
`testimonials`, `faq`, `social`. See [`examples/cafe-fa/site.yaml`](examples/cafe-fa/site.yaml).

## CLI

| Command | What it does |
|---|---|
| `sitesaz init [dir]` | Create a starter `site.yaml` |
| `sitesaz validate [dir]` | Check the file and explain any problems |
| `sitesaz build [dir] -o dist [--theme minimal] [--base-url URL]` | Render the site |
| `sitesaz serve [dir] -p 8000` | Dev server with auto-rebuild |
| `sitesaz jalali [date]` | `2026-12-15` → `۱۴۰۵/۰۹/۲۴`, and back |

## Live demo

Every push to `main` builds `examples/cafe-fa` and publishes it with GitHub Pages
(`.github/workflows/pages.yml`). Enable Pages → "GitHub Actions" in repo settings.

## Deploy your own site

The output folder is plain HTML/CSS, so upload it anywhere: GitHub Pages,
Cloudflare Pages, Netlify, ArvanCloud object storage, or any Nginx/Caddy server.

## Roadmap

- [ ] More themes (restaurant, salon, clinic)
- [ ] Image optimisation (WebP, `srcset`)
- [ ] Arabic and Kurdish (Sorani) locales
- [ ] Contact form via a serverless endpoint
- [ ] `sitesaz deploy` to GitHub Pages in one command

## Contributing

Issues and pull requests are welcome. Run the tests with:

```bash
pip install -e ".[dev]" && pytest
```

## Author

Created and maintained by **Farham Ghahremani** · [GitHub](https://github.com/Farhamghahremani).
If Sitesaz helped your business, a ⭐ on the repo means a lot.

## License

[MIT](LICENSE) © 2026 Farham Ghahremani
