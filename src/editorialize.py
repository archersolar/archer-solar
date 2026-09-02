#!/usr/bin/env python3
"""Apply the editorial layer to the inner pages.

Six transformations, each of which breaks the "centred head + uniform grid"
rhythm that made every page read the same:

  T1  every other section head becomes left-aligned with a rule
  T2  vertical step timelines become horizontal rails with ghost numerals
  T3  the FAQ moves onto a tinted ground inside a floating panel, two columns
  T4  one card grid per page gets 3D glass icons
  T5  a full-bleed marquee strip lands under the hero
  T6  split layouts get directional reveals instead of one uniform fade

Re-runnable: each transform checks for its own output first.
"""
import re, pathlib, sys

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "pages"
GLASS = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "glass").glob("*.svg")}


# ── per-page configuration ────────────────────────────────────────────────
# strip  : facts for the marquee
# icons  : which grid gets glass icons, and which icons
CONFIG = {
 "homes": dict(
   strip=[("₹78,000","subsidy for eligible homes"),("3 kW","where the subsidy caps"),
          ("RCC or sheet","we install on both"),("Free","site assessment, no obligation"),
          ("Gujarat","300+ days of sunshine a year")],
   icons=("why", ["rupee","shield","application","meter","home","panel"])),
 "commercial": dict(
   strip=[("On-site","generation where you already consume"),("Sanctioned load","system sized against it"),
          ("Engineered","structures built for your roof"),("1–3 weeks","typical equipment procurement"),
          ("After handover","monitoring and service continue")],
   icons=("why-archer", ["shield","panel","home","bank","calendar","meter"])),
 "housing-society": dict(
   strip=[("₹18,000/kW","central assistance for eligible societies"),("₹90 lakh","stated maximum"),
          ("500 kW","eligible up to"),("Lifts · pumps · lighting","the loads solar offsets"),
          ("Committee-ready","proposals your members can evaluate")],
   icons=("why-archer", ["home","bolt","shield","panel","bank","meter"])),
 "off-grid-solar": dict(
   strip=[("Battery-first","storage sized to your backup need"),("1–3 days","autonomy you can choose"),
          ("No grid required","power where the line doesn't reach"),("Load-based","sized from your appliances"),
          ("Not subsidy-eligible","off-grid sits outside PM Surya Ghar")],
   icons=("why-archer", ["bolt","panel","shield","home","meter","application"])),
 "on-grid-solar": dict(
   strip=[("No battery","fewer components, lower cost"),("₹78,000","subsidy for eligible households"),
          ("Solar first","your home draws from the array before the grid"),
          ("Surplus exported","under the applicable metering rules"),
          ("Shuts down in an outage","that's a safety requirement")],
   icons=("why-archer", ["panel","meter","shield","bolt","home","calendar"])),
 "become-a-partner": dict(
   strip=[("No EPC team needed","we handle design and execution"),("You keep the customer","the relationship stays yours"),
          ("4 models","referral, sales, installation, channel"),("End to end","survey through commissioning"),
          ("Long-term","built for repeat projects")],
   icons=("get", ["application","shield","panel","meter","bank","home"])),
 "refer-earn": dict(
   strip=[("1 minute","that's all the form takes"),("No selling","you don't need to know solar"),
          ("Unlimited","submit multiple genuine referrals"),("We handle","assessment, proposal, install, service"),
          ("You earn","when the qualifying project completes")],
   icons=("why", ["shield","panel","home","bolt","application","meter"])),
 "about-us": dict(
   strip=[("EPC","design, supply, install, commission, support"),("5 offices","across Gujarat"),
          ("Own team","not a chain of subcontractors"),("Proper materials","selected for the project"),
          ("Service after","the relationship doesn't end at handover")],
   icons=("values", ["shield","home","bolt","meter"])),
 "locations": dict(
   strip=[("5 offices","Ahmedabad · Vadodara · Gandhinagar · Godhra · Lunawada"),
          ("26 talukas","and towns served this year"),("309","installations in FY 2025–26"),
          ("Local teams","faster surveys, faster service")],
   icons=None),
 "rooftop-solar-in-gujarat": dict(
   strip=[("5 offices","across the state"),("26 talukas","and towns served"),
          ("309","installations in FY 2025–26"),("300+ days","of sunshine a year"),
          ("₹78,000","subsidy for eligible households")],
   icons=None),
 "contact-us": dict(strip=None, icons=None),
 "solar-calculator": dict(
   strip=[("One slider","no sign-up, no email gate"),("Your bill","is the only input"),
          ("25 years","cumulative savings shown"),("Free","assessment for the real number")],
   icons=None),
}

CITY_STRIP = [("Local team","assigned to your nearest office"),("Your bill","is where sizing starts"),
              ("₹78,000","subsidy for eligible households"),("Free","assessment, no obligation"),
              ("Home · business · society","whatever you're powering")]
CITY_ICONS = ("why", None)   # the city "why" block is a split, handled separately


# ── T1 · alternate section heads ──────────────────────────────────────────
HEAD = re.compile(
    r'<div class="section-head reveal">\s*'
    r'(?:<span class="(eyebrow|ph-eyebrow)"[^>]*>(.*?)</span>\s*)?'
    r'<h2([^>]*)>(.*?)</h2>\s*'
    r'(?:<p[^>]*>(.*?)</p>\s*)?'
    r'</div>', re.S)


def alternate_heads(html):
    if 'class="head-left' in html:
        return html
    i = {"n": 0}

    def repl(m):
        i["n"] += 1
        if i["n"] % 2 == 0:                      # leave every other one centred
            return m.group(0)
        ec, etxt, hattr, htxt, ptxt = m.groups()
        out = ['<div class="head-left reveal">']
        if etxt:
            out.append(f'<span class="{ec}">{etxt}</span>')
        out.append(f'<h2{hattr}>{htxt}</h2>')
        if ptxt:
            out.append(f'<p class="lede">{ptxt}</p>')
        out.append('<div class="rule"></div></div>')
        return "".join(out)

    return HEAD.sub(repl, html)


# ── T2 · steps become a rail ──────────────────────────────────────────────
STEPS = re.compile(r'<div class="steps">(.*?)</div>\s*(?=<!--|</div>\s*</section>|<div class="reveal")', re.S)
STEP_NUM = re.compile(r'<div class="step-num">(.*?)</div>\s*<div class="step-body">', re.S)


def parse_steps(block):
    """Split on the step boundary rather than regex-matching the whole step —
    a non-greedy body match stops inside any nested div (e.g. a .chain row)."""
    out = []
    for chunk in block.split('<div class="step reveal">')[1:]:
        m = STEP_NUM.search(chunk)
        if not m:
            continue
        body = chunk[m.end():]
        body = body.rstrip()
        for _ in range(2):                       # close step-body, then step
            i = body.rfind("</div>")
            if i == -1:
                break
            body = body[:i].rstrip()
        out.append((m.group(1), body))
    return out



def steps_to_rail(html):
    if 'class="rail-wrap"' in html:
        return html

    def repl(m):
        cards = []
        for num, body in parse_steps(m.group(1)):
            cards.append(f'<div class="rail-card"><span class="rn">{num}</span>{body}</div>')
        if len(cards) < 4:
            return m.group(0)
        nav = ('<div class="rail-nav">'
               '<button class="rail-btn" data-rail-prev aria-label="Previous steps">'
               '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M15 6l-6 6 6 6" '
               'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
               '<button class="rail-btn" data-rail-next aria-label="More steps">'
               '<svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M9 6l6 6-6 6" '
               'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>')
        return (f'<div class="rail-wrap reveal" data-rail><div class="rail">{"".join(cards)}</div>{nav}</div>')

    return STEPS.sub(repl, html)


# ── T3 · FAQ onto a ground, in a panel, two columns ───────────────────────
FAQ_ITEM = re.compile(r'<div class="faq-item">.*?</div>\s*</div>\s*</div>', re.S)


def faq_panel(html):
    """Rebuild the FAQ section from its items rather than splicing around it —
    regex surgery on nested divs is how you lose a closing tag."""
    if 'class="faq-2col"' in html:
        return html
    m = re.search(r'<section[^>]*id="faq"[^>]*>(.*?)</section>', html, re.S)
    if not m:
        return html
    body = m.group(1)
    items = FAQ_ITEM.findall(body)
    if len(items) < 6:
        return html
    head = re.search(r'<div class="(?:section-head|head-left) reveal">.*?</div>\s*(?=<div class="(?:panel|faq-list))',
                     body, re.S)
    head_html = head.group(0).strip() if head else ""
    half = (len(items) + 1) // 2
    section = ('<section class="ground" id="faq">\n  <div class="container">\n'
               f'    {head_html}\n    <div class="panel reveal">\n      <div class="faq-2col">\n'
               f'        <div class="faq-list" style="max-width:none;">{"".join(items[:half])}</div>\n'
               f'        <div class="faq-list" style="max-width:none;">{"".join(items[half:])}</div>\n'
               '      </div>\n    </div>\n  </div>\n</section>')
    return html[:m.start()] + section + html[m.end():]


# ── T4 · glass icons on one card grid ─────────────────────────────────────
def add_icons(html, section_id, icons):
    if not icons or 'class="gi"' in html:
        return html
    m = re.search(r'(<section[^>]*id="' + section_id + r'"[^>]*>)(.*?)(</section>)', html, re.S)
    if not m:
        print(f"    !! grid section #{section_id} not found")
        return html
    body = m.group(2)
    n = {"i": 0}

    def repl(card):
        if n["i"] >= len(icons):
            return card.group(0)
        icon = GLASS[icons[n["i"]]]
        n["i"] += 1
        inner = card.group(2)
        # drop the flat icon chip if the card has one
        inner = re.sub(r'<div class="bi">.*?</div>\s*', "", inner, count=1, flags=re.S)
        return f'{card.group(1)}<div class="gi-md" style="margin-bottom:16px;">{icon}</div>{inner}'

    body = re.sub(r'(<div class="bcard[^"]*"[^>]*>)(.*?)(?=</div>\s*(?:<div class="bcard|</div>))',
                  lambda c: repl(c), body, flags=re.S)
    return html[:m.start(2)] + body + html[m.end(2):]


# ── T5 · marquee strip ────────────────────────────────────────────────────
def add_strip(html, facts):
    if not facts or 'class="strip bleed"' in html:
        return html
    items = "".join(f'<span class="strip-item"><b>{a}</b> {b}</span>' for a, b in facts)
    strip = (f'\n<!-- ================= MARQUEE ================= -->\n'
             f'<div class="strip bleed" aria-hidden="true"><div class="strip-track">{items}{items}</div></div>\n')
    m = re.search(r'</section>\s*\n', html)   # right after the hero
    if not m:
        return html
    return html[:m.end()] + strip + html[m.end():]


# ── T6 · directional reveals on splits ────────────────────────────────────
def vary_reveals(html):
    def repl(m):
        cls, inner = m.group(1), m.group(2)
        inner = inner.replace('class="reveal"', 'class="reveal rv-l"', 1)
        if inner.count('class="reveal"'):
            inner = inner.replace('class="reveal"', 'class="reveal rv-r"', 1)
        return f'<div class="{cls}">{inner}'
    return re.sub(r'<div class="(split|split-a|split-b|split-c)">(.*?)(?=<section|</div>\s*</div>\s*</section>)',
                  repl, html, flags=re.S)


# ── driver ────────────────────────────────────────────────────────────────
def process(path, cfg):
    html = orig = path.read_text(encoding="utf-8")
    html = alternate_heads(html)
    html = steps_to_rail(html)
    html = faq_panel(html)
    if cfg.get("icons"):
        sid, icons = cfg["icons"]
        if icons:
            html = add_icons(html, sid, icons)
    html = add_strip(html, cfg.get("strip"))
    html = vary_reveals(html)
    if html != orig:
        path.write_text(html, encoding="utf-8")
        print(f"  editorialised {path.name}")
    else:
        print(f"  no change      {path.name}")


if __name__ == "__main__":
    for name, cfg in CONFIG.items():
        p = SRC / f"{name}.html"
        if p.exists():
            process(p, cfg)
        else:
            print(f"  !! missing {name}.html")
    tpl = ROOT / "city-template.html"
    process(tpl, dict(strip=CITY_STRIP, icons=None))
