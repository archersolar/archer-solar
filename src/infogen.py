#!/usr/bin/env python3
"""Archer Solar — infographic generator.

Charts for content that is currently a table or a paragraph but is really
quantitative. Every number here comes from the site's own published figures:

  * stage durations      -> the commercial timeline table
  * 59.26 sq ft per kW   -> implied consistently by the existing calculator
  * 80% DoD, 90% round-trip -> the constants in js/offgrid-sizer.js

Nothing is invented. Where a value genuinely varies, the chart says so rather
than picking a number.
"""
import pathlib

OUT = pathlib.Path(__file__).parent / "info"
OUT.mkdir(exist_ok=True)

INK, SOFT, FAINT, LINE = "#0a1f2e", "#4d6274", "#8a9dac", "#e2edf3"
BRAND, BRAND2, LIGHT = "#21b2ff", "#0c93e0", "#8fdcff"


def f(n):
    return f"{n:g}"


def defs(uid, dark=False):
    return f'''<defs>
  <linearGradient id="ig{uid}Bar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{'#1a8fd4' if not dark else '#3fb6f5'}"/>
    <stop offset="100%" stop-color="{'#6fd0ff' if not dark else '#a9e4ff'}"/>
  </linearGradient>
  <linearGradient id="ig{uid}Soft" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{BRAND}" stop-opacity=".28"/>
    <stop offset="100%" stop-color="{BRAND}" stop-opacity=".1"/>
  </linearGradient>
  <linearGradient id="ig{uid}Up" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="#0c93e0"/><stop offset="100%" stop-color="#8fdcff"/>
  </linearGradient>
  <linearGradient id="ig{uid}Fade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{BRAND}" stop-opacity=".42"/>
    <stop offset="55%" stop-color="{BRAND}" stop-opacity=".18"/>
    <stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/>
  </linearGradient>
  <pattern id="ig{uid}Hatch" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
    <rect width="7" height="7" fill="{BRAND}" opacity=".08"/>
    <line x1="0" y1="0" x2="0" y2="7" stroke="{BRAND}" stroke-width="2.4" opacity=".35"/>
  </pattern>
</defs>'''


def wrap(name, w, h, body, label, uid, dark=False):
    doc = (f'<svg class="info" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
           f'{defs(uid, dark)}{body}</svg>')
    (OUT / f"{name}.svg").write_text(doc, encoding="utf-8")
    return doc


def bar(x, y, w, h, uid, *, delay=0, rx=5, fill=None, cls="ig-bar"):
    return (f'<rect class="{cls}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" '
            f'fill="{fill or f"url(#ig{uid}Bar)"}" style="transition-delay:{delay}ms"/>')


TONE = {INK: "ig-t1", SOFT: "ig-t2", FAINT: "ig-t3", BRAND2: "ig-t4"}


def txt(x, y, s, *, size=12.5, fill=SOFT, weight=600, anchor="start", mono=False):
    """Tone is a class, not a fill — the same chart has to read on white and on blue."""
    fam = '"IBM Plex Mono",monospace' if mono else '"Plus Jakarta Sans",sans-serif'
    cls = TONE.get(fill, "ig-t2")
    return (f'<text class="{cls}" x="{f(x)}" y="{f(y)}" font-family="{fam}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')


# ═══════════════════════════════════════════════════ 1 · project timeline
def timeline():
    """Commercial project stages on a day axis.

    Three fixed columns — stage name, the bar track, duration — so nothing
    floats and nothing can collide. Open-ended stages fade out to the right
    instead of being hatched, which was illegible under its own label.
    """
    uid, W, H = "TL", 720, 402
    NAME_R, X0, X1, DUR_L = 190, 208, 582, 600   # widest label is 'Approvals, where applicable'
    DAYS = 42
    px = lambda d: X0 + (X1 - X0) * d / DAYS

    #  name                        minStart minEnd maxEnd  open   duration
    rows = [
        ("Initial consultation",        0,  1,  2, False, "1–2 days"),
        ("Site survey",                 1,  2,  5, False, "1–3 days"),
        ("System design & proposal",    2,  4, 10, False, "2–5 days"),
        ("Finalisation & documents",    4,  6, 17, False, "2–7 days"),
        ("Approvals, where applicable", 6,  6, 17, True,  "varies"),
        ("Equipment procurement",       6, 13, 38, False, "1–3 weeks"),
        ("Installation",               13, 13, 38, True,  "varies"),
        ("Testing & commissioning",    13, 14, 40, False, "1–2 days"),
    ]

    out = []
    # axis
    for d in range(0, DAYS + 1, 7):
        out.append(f'<line x1="{f(px(d))}" y1="60" x2="{f(px(d))}" y2="{H-58}" class="ig-grid" stroke-width="1"/>')
        out.append(txt(px(d), 50, "start" if not d else f"{d//7}w", size=10.5, fill=FAINT,
                       weight=700, anchor="middle", mono=True))
    out.append(txt(X0, 30, "CUMULATIVE ELAPSED TIME", size=10.5, fill=FAINT, weight=700, mono=True))
    out.append(txt(DUR_L, 30, "THIS STAGE", size=10.5, fill=FAINT, weight=700, mono=True))

    y = 72
    for i, (name, s0, s1, s2, open_ended, dur) in enumerate(rows):
        out.append(txt(NAME_R, y + 14, name, size=12.8, fill=INK, weight=700, anchor="end"))
        if open_ended:
            # fades out rather than ending — the duration genuinely isn't known
            out.append(f'<rect class="ig-bar" x="{f(px(s0))}" y="{f(y)}" width="{f(X1-px(s0))}" '
                       f'height="20" rx="6" fill="url(#ig{uid}Fade)" style="transition-delay:{i*70}ms"/>')
            out.append(f'<path class="ig-arrow" d="M{f(X1+4)} {f(y+10)}h9m-4-4l4 4-4 4" stroke="{BRAND}" '
                       f'stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round" '
                       f'style="transition-delay:{i*70+200}ms"/>')
        else:
            out.append(bar(px(s0), y, px(s2) - px(s0), 20, uid, delay=i*70, rx=6,
                           fill=f"url(#ig{uid}Soft)"))
            out.append(bar(px(s0), y, max(px(s1) - px(s0), 6), 20, uid, delay=i*70 + 90, rx=6))
        out.append(txt(DUR_L, y + 14, dur, size=12.2,
                       fill=BRAND2 if not open_ended else FAINT, weight=700, mono=True))
        y += 36

    out.append(f'<line x1="{f(X0)}" y1="{H-58}" x2="{f(X1)}" y2="{H-58}" class="ig-grid" stroke-width="1.5"/>')

    # legend
    ly = H - 32
    out.append(f'<rect x="{f(X0)}" y="{f(ly-9)}" width="26" height="11" rx="4" fill="url(#ig{uid}Bar)"/>')
    out.append(txt(X0 + 34, ly, "fastest path", size=11.2, fill=SOFT, weight=600))
    out.append(f'<rect x="{f(X0+126)}" y="{f(ly-9)}" width="26" height="11" rx="4" fill="url(#ig{uid}Soft)"/>')
    out.append(txt(X0 + 160, ly, "slower path", size=11.2, fill=SOFT, weight=600))
    out.append(f'<rect x="{f(X0+256)}" y="{f(ly-9)}" width="26" height="11" rx="4" fill="url(#ig{uid}Fade)"/>')
    out.append(txt(X0 + 290, ly, "depends on your project", size=11.2, fill=SOFT, weight=600))

    return wrap("timeline", W, H, "".join(out),
                "Gantt chart of commercial solar project stages against a six-week axis. "
                "Approvals and installation fade out because their duration depends on the project", uid)


# ═══════════════════════════════════════════════════ 2 · battery derating
def battery():
    """Why a 10 kWh need is not a 10 kWh battery."""
    uid, W, H = 720, 720, 330
    W, H = 720, 330
    uid = "BT"
    base, top = 258, 92
    stages = [
        ("Energy you need", "10.0", "kWh per day", 10.0, ""),
        ("÷ 0.80 usable", "12.5", "depth of discharge", 12.5, "Most chemistries should not be run flat"),
        ("÷ 0.90 efficiency", "13.9", "charge / discharge losses", 13.9, "Energy is lost going in and coming out"),
        ("Battery to specify", "≈14", "kWh rated capacity", 14.0, "40% more than the number you started with"),
    ]
    maxv = 14.0
    slot, bw = 168, 92
    out = [txt(28, 30, "SIZING A BATTERY FROM A 10 kWh DAILY NEED", size=10.5, fill=FAINT, weight=700, mono=True)]
    out.append(f'<line x1="28" y1="{base}" x2="{W-28}" y2="{base}" class="ig-grid" stroke-width="1.5"/>')

    for i, (label, val, unit, v, note) in enumerate(stages):
        x = 46 + i * slot
        h = (base - top) * (v / maxv)
        last = i == len(stages) - 1
        out.append(f'<rect class="ig-grow" x="{f(x)}" y="{f(base-h)}" width="{bw}" height="{f(h)}" rx="7" '
                   f'fill="url(#ig{uid}Up)" opacity="{1 if last else .55}" '
                   f'style="transition-delay:{i*130}ms"/>')
        out.append(txt(x + bw/2, base - h - 38, val, size=27, fill=INK, weight=700, anchor="middle", mono=True))
        out.append(txt(x + bw/2, base - h - 16, unit, size=10.5, fill=FAINT, weight=700, anchor="middle"))
        out.append(txt(x + bw/2, base + 22, label, size=12.4, fill=INK if last else SOFT,
                       weight=800 if last else 700, anchor="middle"))
        if note:
            for j, line in enumerate(_wrap(note, 26)):
                out.append(txt(x + bw/2, base + 40 + j*14, line, size=10.8, fill=FAINT, weight=600, anchor="middle"))
        if i < len(stages) - 1:
            ax = x + bw + 16
            out.append(f'<path class="ig-arrow" d="M{f(ax)} {f(base-46)}h{f(slot-bw-32)}m-8-5l8 5-8 5" '
                       f'stroke="{BRAND}" stroke-width="2" fill="none" stroke-linecap="round" '
                       f'stroke-linejoin="round" style="transition-delay:{i*130+120}ms"/>')
    return wrap("battery", W, H, "".join(out),
                "Bar chart showing a 10 kWh daily requirement growing to a 14 kWh rated battery "
                "once depth of discharge and round-trip efficiency are applied", uid)


def _wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines


# ═══════════════════════════════════════════════════ 3 · size comparator
def sizes():
    """System size against the roof area it needs — 59.26 sq ft/kW, the site's own figure."""
    uid, W, H = "SZ", 720, 376
    SQFT = 59.26
    rows = [(1, "Lower consumption"), (2, "Small households"), (3, "Typical home · subsidy caps here"),
            (5, "Higher consumption, multiple ACs"), (10, "Large homes and bungalows")]
    X0, maxw = 150, 400
    out = []
    y = 34
    for i, (kw, note) in enumerate(rows):
        w = maxw * kw / 10
        cap = kw == 3
        out.append(txt(132, y + 25, f"{kw} kW", size=19, fill=INK, weight=800, anchor="end", mono=True))
        out.append(bar(X0, y, w, 38, uid, delay=i*100, rx=6))
        # panel grid inside the bar reads as an array
        cols = max(2, round(kw * 2.2))
        for c in range(1, cols):
            cx = X0 + w * c / cols
            out.append(f'<line class="ig-fade" x1="{f(cx)}" y1="{f(y+5)}" x2="{f(cx)}" y2="{f(y+33)}" '
                       f'stroke="#fff" stroke-width="1.4" opacity=".45" style="transition-delay:{i*100+250}ms"/>')
        out.append(txt(X0 + w + 14, y + 17, f"{round(kw*SQFT)} sq ft", size=13.5, fill=INK, weight=700, mono=True))
        out.append(txt(X0 + w + 14, y + 32, note, size=11.2, fill=FAINT, weight=600))
        if cap:
            out.append(f'<rect x="{f(X0-5)}" y="{f(y-6)}" width="{f(w+10)}" height="50" rx="9" fill="none" '
                       f'stroke="{BRAND}" stroke-width="1.6" stroke-dasharray="5 4" opacity=".65"/>')
        y += 56
    out.append(txt(28, H - 16, "Roof area at 59 sq ft per kW. Actual layout depends on shading, orientation "
                               "and obstructions on your terrace.", size=11.2, fill=FAINT, weight=600))
    return wrap("sizes", W, H, "".join(out),
                "Horizontal bars comparing 1 to 10 kW systems and the roof area each needs, "
                "with 3 kW marked as the point the subsidy caps", uid)


# ═══════════════════════════════════════════════════ 4 · society load map
def loadmap():
    """Which shared loads run when, against the hours solar is actually generating."""
    uid, W, H = "LM", 720, 320
    X0, X1 = 178, 690
    hx = lambda h: X0 + (X1 - X0) * h / 24
    loads = [
        ("Lifts",              [(6, 11), (16, 23)]),
        ("Water pumps",        [(5, 9), (17, 20)]),
        ("Corridor lighting",  [(0, 7), (18, 24)]),
        ("Parking & security", [(0, 24)]),
        ("Clubhouse",          [(16, 22)]),
    ]
    out = [f'<rect class="ig-fade" x="{f(hx(7))}" y="44" width="{f(hx(18)-hx(7))}" height="196" rx="10" '
           f'fill="url(#ig{uid}Soft)"/>']
    out.append(txt(hx(12.5), 36, "SOLAR IS GENERATING", size=10.5, fill=BRAND2, weight=700,
                   anchor="middle", mono=True))
    for h in range(0, 25, 4):
        out.append(f'<line x1="{f(hx(h))}" y1="44" x2="{f(hx(h))}" y2="248" class="ig-grid" stroke-width="1"/>')
        out.append(txt(hx(h), 268, f"{h:02d}:00", size=10.5, fill=FAINT, weight=600, anchor="middle", mono=True))

    y = 58
    for i, (name, spans) in enumerate(loads):
        out.append(txt(164, y + 13, name, size=12.4, fill=INK, weight=700, anchor="end"))
        for s, e in spans:
            lit = not (e <= 7 or s >= 18)
            # one class attribute only — a second one is silently dropped
            cls = "ig-bar" if lit else "ig-bar ig-off"
            fillattr = f'fill="url(#ig{uid}Bar)"' if lit else ""
            out.append(f'<rect class="{cls}" x="{f(hx(s))}" y="{f(y)}" width="{f(hx(e)-hx(s))}" '
                       f'height="18" rx="5" {fillattr} style="transition-delay:{i*90}ms"/>')
        y += 38
    out.append(txt(28, H - 34, "Solid blue = the part of a load that falls inside generating hours.",
                   size=11.4, fill=SOFT, weight=600))
    out.append(txt(28, H - 16, "Illustrative pattern only — your society's actual profile comes out of its "
                               "own bills and load list.", size=11.2, fill=FAINT, weight=600))
    return wrap("loadmap", W, H, "".join(out),
                "Timeline of shared society loads across 24 hours with the solar generating "
                "window highlighted", uid)


if __name__ == "__main__":
    timeline(); battery(); sizes(); loadmap()
    for p in sorted(OUT.glob("*.svg")):
        print(f"  {p.name:<16} {p.stat().st_size:>5} bytes")
