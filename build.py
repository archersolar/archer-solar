#!/usr/bin/env python3
"""Archer Solar static site builder.

src/pages/<slug>.html  ->  <slug>.html
Each page source starts with an HTML comment block of key: value metadata,
then the <main> content. Header/footer/head are injected from src/partials.
"""
import os, re, sys, pathlib

ROOT = pathlib.Path(__file__).parent
HEADER = (ROOT/"src/partial-header.html").read_text(encoding="utf-8")
FOOTER = (ROOT/"src/partial-footer.html").read_text(encoding="utf-8")
FOOTER = FOOTER.replace("</body></html>", "").rstrip()

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
 '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
 '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900'
 '&family=IBM+Plex+Mono:wght@500;600;700&display=swap" rel="stylesheet">')

TPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<link rel="icon" type="image/png" href="assets/logo-archer-solar.png">
{fonts}
<link rel="stylesheet" href="css/site.css">
<link rel="stylesheet" href="css/pages.css">
<link rel="stylesheet" href="css/scene.css">
<link rel="stylesheet" href="css/editorial.css">
<link rel="stylesheet" href="css/interactive.css">
<link rel="stylesheet" href="css/polish.css">
<!-- Google Analytics 4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-L5VYJRCWKK"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-L5VYJRCWKK');
</script>
<!-- Meta Pixel -->
<script>
!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '760188896483171');
fbq('track', 'PageView');
document.addEventListener('click', function(e){{
  var a = e.target.closest && e.target.closest('a[href^="tel:"], a[href*="wa.me"], a[href*="whatsapp"]');
  if (a) fbq('track', 'Contact');
}});
</script>
<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id=760188896483171&ev=PageView&noscript=1"/></noscript>
{extra_head}
</head>
<body{body_attr}>
<a class="skip" href="#main">Skip to content</a>
{header}
<main id="main">
{main}
</main>
{footer}
<script src="js/site.js"></script>
<script src="js/interactive.js"></script>
<script src="js/tools.js"></script>
{extra_js}
</body>
</html>
"""


SITE_URL = "https://archersolar.in"

def canonical_for(slug: str) -> str:
    """The homepage's canonical is the bare root, not /index.html."""
    return SITE_URL + ("/" if slug == "index" else f"/{slug}.html")


GI_BLOCK = re.compile(r'<svg class="gi"[^>]*>.*?</svg>', re.S)
GI_ID = re.compile(r'id="(gi[A-Za-z]+)"')


def uniquify_icon_ids(html: str) -> str:
    """Make every inlined glass icon's internal ids unique to its instance.

    The generator scopes ids per icon name, which is enough for one copy. The
    moment the same icon appears twice on a page those ids collide and only the
    first gradient definition wins — so re-scope them per occurrence here.
    """
    counter = {"n": 0}

    def fix_block(m):
        block = m.group(0)
        counter["n"] += 1
        tag = f"_{counter['n']}"
        for ident in set(GI_ID.findall(block)):
            block = (block.replace(f'id="{ident}"', f'id="{ident}{tag}"')
                          .replace(f"url(#{ident})", f"url(#{ident}{tag})"))
        return block

    return GI_BLOCK.sub(fix_block, html)



PHOTO_SLOT = re.compile(
    r'(<(?:figure|div) class="(?:photo|ba-pane)[^"]*"[^>]*>)\s*'
    r'<div class="photo-in">.*?<b>(.*?)</b>.*?<code>([^<]+)</code>.*?</div>\s*'
    r'(</(?:figure|div)>)', re.S)


def link_photos(html: str) -> str:
    """Swap a photo placeholder for a real <img> once its file exists.

    The placeholder stays in the page source, so dropping a file into assets/
    activates it on the next build and removing it puts the placeholder back.
    """
    def repl(m):
        open_tag, title, path, close_tag = m.groups()
        if not (ROOT / path).exists():
            return m.group(0)
        alt = re.sub(r'^Photo:\s*', '', title).strip()
        alt = alt[0].upper() + alt[1:] if alt else "Archer Solar installation"
        # flag the frame so it drops the placeholder chrome and lets the
        # photo keep its own aspect ratio instead of being cropped to fit
        lit = open_tag.replace('class="photo', 'class="photo has-img', 1) \
                      .replace('class="ba-pane', 'class="ba-pane has-img', 1)
        return (f'{lit}<img src="{path}" alt="{alt}" loading="lazy" '
                f'decoding="async">{close_tag}')
    return PHOTO_SLOT.sub(repl, html)


def parse(src: str):
    meta, body = {}, src
    m = re.match(r"\s*<!--meta\s*(.*?)-->\s*", src, re.S)
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = src[m.end():]
    return meta, body

def build_one(path: pathlib.Path):
    slug = path.stem
    meta, main = parse(path.read_text(encoding="utf-8"))
    html = TPL.format(
        title=meta.get("title", "Archer Solar"),
        description=meta.get("description", ""),
        slug=slug,
        canonical=canonical_for(slug),
        fonts=FONTS,
        extra_head=meta.get("extra_head", ""),
        body_attr=(" class=\"%s\"" % meta["body_class"]) if meta.get("body_class") else "",
        header=HEADER,
        main=main.strip(),
        footer=FOOTER,
        extra_js=meta.get("extra_js", ""),
    )
    html = link_photos(uniquify_icon_ids(html))
    (ROOT/f"{slug}.html").write_text(html, encoding="utf-8")
    return slug, len(html)


def city_schema(slug, c, page_slug):
    """LocalBusiness JSON-LD for cities with a real office; Service for the rest.

    Only genuine staffed offices get LocalBusiness — marking up a location that
    does not exist is a manual-action risk, not a shortcut.
    """
    import json as _json
    url = f"https://archersolar.in/{page_slug}.html"
    postal = c.get("postal")
    if not postal:
        node = {
            "@context": "https://schema.org", "@type": "Service",
            "serviceType": "Rooftop solar installation",
            "provider": {"@type": "Organization", "name": "Archer Solar",
                         "url": "https://archersolar.in/"},
            "areaServed": {"@type": "City", "name": c["city"]},
            "url": url,
        }
        return '<script type="application/ld+json">' + _json.dumps(node, ensure_ascii=False) + "</script>"
    addr = {"@type": "PostalAddress",
            "streetAddress": postal["streetAddress"],
            "addressLocality": postal["addressLocality"],
            "addressRegion": "Gujarat", "addressCountry": "IN"}
    if postal.get("postalCode"):
        addr["postalCode"] = postal["postalCode"]
    node = {
        "@context": "https://schema.org",
        "@type": "HomeAndConstructionBusiness",
        "@id": url + "#localbusiness",
        "name": "Archer Solar",
        "legalName": "Archer Renewable Private Limited",
        "url": url,
        "telephone": "+91-80000-41003",
        "image": "https://archersolar.in/assets/logo-archer-solar.png",
        "priceRange": "₹₹",
        "address": addr,
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],
            "opens": "10:00", "closes": "19:00"}],
        "areaServed": [{"@type": "Place", "name": a} for a in c.get("areas", [])],
        "parentOrganization": {"@type": "Organization", "name": "Archer Solar",
                               "url": "https://archersolar.in/"},
    }
    if postal.get("gbp"):
        node["sameAs"] = [postal["gbp"]]
    return '<script type="application/ld+json">' + _json.dumps(node, ensure_ascii=False) + "</script>"


CITY_TEMPLATE = ROOT/"src/city-template.html"
CITIES_DATA   = ROOT/"src/cities.json"

def build_cities(only=None):
    """Generate rooftop-solar-in-<slug>.html from one template + cities.json."""
    import json
    if not CITY_TEMPLATE.exists() or not CITIES_DATA.exists():
        return []
    tpl = CITY_TEMPLATE.read_text(encoding="utf-8")
    cities = json.loads(CITIES_DATA.read_text(encoding="utf-8"))
    built = []
    for slug, c in cities.items():
        page_slug = f"rooftop-solar-in-{slug}"
        if only and page_slug not in only:
            continue
        pills = "\n".join(
            f'        <span class="pill">{a}</span>' for a in c["areas"]
        )
        addr = c.get("office") or c.get("nearest", "")
        body = (tpl
                .replace("{{CITY_UPPER}}", c["city"].upper())
                .replace("{{CITY_SLUG}}", slug)
                .replace("{{HERO_PLACE}}", c.get("nearest_city") or c["city"])
                .replace("{{CITY}}", c["city"])
                .replace("{{INTRO}}", c["intro"])
                .replace("{{AREA_PILLS}}", pills)
                .replace("{{OFFICE_LABEL}}", c["office_label"])
                .replace("{{OFFICE_ADDRESS}}", addr)
                .replace("{{MAPS}}", c["maps"]))
        desc = (f'Rooftop solar in {c["city"]} for homes, businesses, industries and '
                f'housing societies. Free assessment from your electricity bill — '
                f'design, installation, DISCOM process and after-sales support.')
        html = TPL.format(
            title=c["title"], description=desc, slug=page_slug, fonts=FONTS,
            canonical=canonical_for(page_slug),
            extra_head=city_schema(slug, c, page_slug), body_attr="", header=HEADER, main=body.strip(),
            footer=FOOTER, extra_js="",
        )
        html = link_photos(uniquify_icon_ids(html))
        (ROOT/f"{page_slug}.html").write_text(html, encoding="utf-8")
        built.append((page_slug, len(html)))
    return built

def main():
    pages = sorted((ROOT/"src/pages").glob("*.html"))
    if len(sys.argv) > 1:
        wanted = set(sys.argv[1:])
        pages = [p for p in pages if p.stem in wanted]
    for p in pages:
        slug, n = build_one(p)
        print(f"  built {slug+'.html':32} {n/1024:7.1f} KB")

    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    for slug, n in build_cities(only):
        print(f"  built {slug+'.html':32} {n/1024:7.1f} KB  (city template)")

if __name__ == "__main__":
    main()
