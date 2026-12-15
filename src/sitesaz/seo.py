"""SEO helpers: schema.org JSON-LD, sitemap.xml, robots.txt, web manifest."""
from __future__ import annotations
import json
from datetime import date

_DAY_SCHEMA = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
               "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}


def json_ld(site, lang: str) -> str:
    d, biz = site.data, site.data["business"]
    contact = d.get("contact", {})
    doc = {
        "@context": "https://schema.org",
        "@type": biz.get("type", "LocalBusiness"),
        "name": site.t(biz["name"], lang),
        "description": site.t(biz.get("tagline", ""), lang),
        "url": d.get("url"),
        "telephone": contact.get("phone"),
        "email": contact.get("email"),
        "priceRange": biz.get("price_range"),
    }
    if contact.get("address"):
        doc["address"] = {"@type": "PostalAddress", "streetAddress": site.t(contact["address"], lang),
                          "addressLocality": site.t(contact.get("city", ""), lang),
                          "addressCountry": contact.get("country")}
    geo = contact.get("geo")
    if geo:
        doc["geo"] = {"@type": "GeoCoordinates", "latitude": geo[0], "longitude": geo[1]}
    specs = []
    for day, value in (d.get("hours") or {}).items():
        if str(value).strip() == "closed":
            continue
        for rng in str(value).split(","):
            opens, closes = [x.strip() for x in rng.split("-")]
            specs.append({"@type": "OpeningHoursSpecification", "dayOfWeek": _DAY_SCHEMA[day],
                          "opens": opens, "closes": closes})
    if specs:
        doc["openingHoursSpecification"] = specs
    socials = [v for v in (d.get("social") or {}).values() if v]
    if socials:
        doc["sameAs"] = socials
    doc = {k: v for k, v in doc.items() if v not in (None, "", [], {})}
    return json.dumps(doc, ensure_ascii=False, indent=2)


def sitemap(base_url: str, paths: list[str]) -> str:
    today = date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{base_url.rstrip('/')}/{p.lstrip('/')}</loc><lastmod>{today}</lastmod></url>"
        for p in paths)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")


def robots(base_url: str | None) -> str:
    out = "User-agent: *\nAllow: /\n"
    if base_url:
        out += f"Sitemap: {base_url.rstrip('/')}/sitemap.xml\n"
    return out


def manifest(site, lang: str, color: str) -> str:
    name = site.t(site.data["business"]["name"], lang)
    return json.dumps({"name": name, "short_name": name[:12], "start_url": ".", "display": "standalone",
                       "background_color": "#ffffff", "theme_color": color, "lang": lang,
                       "dir": "rtl" if lang == "fa" else "ltr",
                       "icons": [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"}]},
                      ensure_ascii=False, indent=2)
