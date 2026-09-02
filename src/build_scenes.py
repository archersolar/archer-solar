#!/usr/bin/env python3
"""Compose every page's hero scene from the shared isometric primitives.

One projection, one light direction, one material language across the site.
Run:  python3 src/build_scenes.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import scenegen as g
from scenegen import (f, box_faces, solar_array, window_grid, ground_glow, sun,
                      beam, flow, floor, svg, plinth, cabinet, pylon, bar, face_group)

W, H = 440, 372
BL, BL2 = g.BRAND, g.BRAND_LT


def building(cx, cy, w, d, h, *, cols, rows, inset, lit_r=(), lit_l=(),
             wcols_r=3, wrows_r=3, wcols_l=2, wrows_l=3, wpad=6, uid="b",
             delay="", array=True):
    """A solar-topped block: contact glow, three shaded faces, windows,
    front edge, rim light, then the array sitting on the roof."""
    b = box_faces(cx, cy, w, d, h)
    sheen = {"d1": "sc-sheen s2", "d2": "sc-sheen s3"}.get(delay, "sc-sheen")
    suffix = (" " + delay) if delay else ""
    parts = [ground_glow(cx, cy, w, d, "sc-shadow" + suffix),
             f'<g class="sc-float{suffix}">', b["left"], b["right"], b["top"],
             window_grid(cx, cy, w, d, h, "right", wcols_r, wrows_r, pad=wpad, lit=lit_r, uid=uid + "r"),
             window_grid(cx, cy, w, d, h, "left", wcols_l, wrows_l, pad=wpad, lit=lit_l, uid=uid + "l"),
             b["front"], b["rim"]]
    if array:
        parts.append(solar_array(cx, cy, w, d, h, inset=inset, cols=cols, rows=rows,
                                 sheen_cls=sheen, uid=uid + "pv"))
    parts.append("</g>")
    return "".join(parts), b


def node(x, y, r=3):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 2.2)}" fill="{BL}" opacity=".18"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{BL2}" opacity=".95"/>')


def caption(x, y, main, sub=None):
    out = [f'<text class="sc-label" x="{f(x)}" y="{f(y)}" text-anchor="middle">{main}</text>']
    if sub:
        out.append(f'<text class="sc-sublabel" x="{f(x)}" y="{f(y + 14)}" text-anchor="middle">{sub}</text>')
    return "".join(out)


# ================================================================= scenes
def city():
    SX, SY = 220, 62
    out = [floor(220, 306, span=200, step=19)]
    for a, b, c in (((54, 246), (122, 240), ""), ((186, 228), (262, 232), " b2"),
                    ((324, 174), (388, 178), " b3")):
        out.append(beam(SX, SY, (a, b), cls="sc-beam" + c))
    out.append(sun(SX, SY, 14))
    out.append(building(88, 262, 46, 46, 34, cols=3, rows=3, inset=7,
                        lit_r=[(0, 0)], lit_l=[(0, 1)], wcols_r=2, wrows_r=1,
                        wcols_l=2, wrows_l=1, wpad=8, uid="h")[0])
    out.append(building(220, 268, 54, 46, 58, cols=4, rows=3, inset=7,
                        lit_r=[(1, 0), (2, 2), (0, 1)], lit_l=[(2, 0), (0, 1)],
                        wcols_r=3, wrows_r=3, wcols_l=2, wrows_l=3, wpad=6,
                        uid="c", delay="d1")[0])
    out.append(building(356, 252, 42, 42, 94, cols=3, rows=3, inset=6,
                        lit_r=[(1, 1), (3, 0), (4, 2), (2, 2)], lit_l=[(0, 1), (3, 0), (4, 1)],
                        wcols_r=3, wrows_r=5, wcols_l=2, wrows_l=5, wpad=5,
                        uid="t", delay="d2")[0])
    out.append(flow("M88 308 Q158 320 228 318 Q296 316 356 294", dash=20, length=460))
    for x, y in ((88, 308), (228, 318), (356, 294)):
        out.append(node(x, y))
    out += [caption(88, 344, "Homes", "RESIDENTIAL"),
            caption(222, 344, "Businesses", "COMMERCIAL"),
            caption(356, 344, "Societies", "SHARED")]
    return svg("city", W, H, "".join(out),
               "Isometric scene: sunlight on rooftop solar across a home, a commercial "
               "building and an apartment society, feeding a shared power rail",
               view="18 16 404 348")


def commercial():
    """One large facility: array, inverter, and a meter that keeps winding down."""
    SX, SY = 132, 58
    out = [floor(210, 300, span=200, step=19)]
    out.append(beam(SX, SY, ((92, 214), (236, 236)), cls="sc-beam"))
    out.append(sun(SX, SY, 13))

    shed, b = building(196, 240, 108, 74, 54, cols=7, rows=4, inset=7,
                       lit_r=[(1, 0), (0, 2)], lit_l=[(0, 1), (1, 3)],
                       wcols_r=3, wrows_r=2, wcols_l=4, wrows_l=2, wpad=7, uid="f")
    out.append(shed)
    # stacks on the far roof edge
    for dx in (-46, -34):
        out.append(f'<g class="sc-float"><rect x="{f(196 + dx)}" y="{f(186 - 16)}" width="6" height="18" rx="1.5" '
                   f'fill="url(#faceR)" stroke="rgba(143,217,255,.2)" stroke-width="0.7"/></g>')

    out.append(flow("M234 314 H300", dash=14, length=90))
    inv, ib = cabinet(316, 292, 22, 20, 34, screen=True, uid="ci")
    out.append(inv)
    out.append(flow("M338 302 H372 V266", dash=12, length=110))

    # output meter
    out.append(f'<circle cx="{f(372)}" cy="{f(238)}" r="26" fill="url(#faceR)" stroke="{BL}" stroke-width="1.4"/>')
    out.append(f'<circle cx="{f(372)}" cy="{f(238)}" r="20" fill="none" stroke="{BL2}" stroke-width="0.8" opacity=".3"/>')
    out.append(f'<path d="M356 246A18 18 0 0 1 388 246" fill="none" stroke="{BL2}" stroke-width="2" opacity=".55" stroke-linecap="round"/>')
    out.append(f'<g class="sc-dial"><path d="M372 238 L372 222" stroke="{BL2}" stroke-width="2.2" stroke-linecap="round"/></g>')
    out.append(f'<circle cx="{f(372)}" cy="{f(238)}" r="3" fill="{BL2}"/>')

    out += [caption(196, 344, "Your facility", "GENERATE ON-SITE"),
            caption(316, 344, "Inverter", "DC → AC"),
            f'<text class="sc-sublabel" x="372" y="284" text-anchor="middle">METERED OUTPUT</text>']
    return svg("commercial", W, H, "".join(out),
               "Isometric scene: a large rooftop array on an industrial facility feeding an "
               "inverter and a metered electricity output",
               view="18 16 404 348")


def society():
    """One tower, one roof, all the shared loads it carries."""
    SX, SY = 128, 60
    out = [floor(220, 306, span=200, step=19)]
    out.append(beam(SX, SY, ((150, 176), (216, 186)), cls="sc-beam"))
    out.append(sun(SX, SY, 13))

    tower, b = building(184, 262, 52, 52, 108, cols=4, rows=4, inset=7,
                        lit_r=[(1, 1), (3, 0), (4, 2), (2, 1), (0, 2)],
                        lit_l=[(0, 1), (2, 0), (4, 1), (3, 1)],
                        wcols_r=3, wrows_r=6, wcols_l=3, wrows_l=6, wpad=5, uid="s")
    out.append(tower)
    out.append(flow("M184 314 Q252 330 316 318", dash=16, length=200))

    # three shared loads on plinths
    loads = [(298, 236, "Lifts", "M-10 10V-10h20v20zM0 -10v20M-5 -4l5-5 5 5M-5 4l5 5 5-5"),
             (348, 268, "Pumps", "M-10 10V-3l10-8 10 8v13zM-4 10V3h8v7M0 -15v5M-6 -13h12"),
             (398, 236, "Lighting", "M0 -12a9 9 0 0 0-5 17v3h10v-3a9 9 0 0 0-5-17zM-4 13h8M-3 17h6")]
    for i, (x, y, label, icon) in enumerate(loads):
        pl, top, near = plinth(x, y, 30, 30, 10)
        out.append(ground_glow(x, y, 30, 30, f"sc-shadow d{i}" if i else "sc-shadow"))
        out.append(pl)
        out.append(f'<g transform="translate({f(top[0])},{f(top[1] - 17)})">'
                   f'<g class="sc-float d{i}" stroke="{BL2}" stroke-width="1.9" fill="none" '
                   f'stroke-linecap="round" stroke-linejoin="round" opacity=".92">'
                   f'<path d="{icon}"/></g></g>')
        out.append(caption(top[0], y + 32, label))

    out.append(caption(184, 344, "Society rooftop", "ONE ARRAY, SHARED LOADS"))
    return svg("society", W, H, "".join(out),
               "Isometric scene: a rooftop array on an apartment tower powering the lifts, "
               "water pumps and common-area lighting below",
               view="18 16 404 348")


def offgrid():
    """Ground-mount array charging a battery bank that carries the house past sunset."""
    out = [floor(220, 300, span=200, step=19)]
    out.append(f'<g opacity=".5"><circle cx="360" cy="66" r="46" fill="url(#sunFar)" opacity=".35"/>'
               f'<path d="M366 50a15 15 0 1 0 12 22 17 17 0 0 1-12-22z" fill="{BL2}" opacity=".55"/></g>')
    out.append(beam(112, 58, ((60, 216), (172, 200)), cls="sc-beam"))
    out.append(sun(112, 58, 13))

    # ground-mounted, tilted array on a frame
    out.append(ground_glow(110, 236, 74, 58, "sc-shadow"))
    out.append('<g class="sc-float">')
    out.append(solar_array(110, 236, 74, 58, 26, inset=3, cols=5, rows=3, uid="og"))
    for dx in (-46, -8, 30):
        out.append(f'<path d="M{f(110 + dx)} {f(248 + abs(dx) * 0.1)}V{f(268 + abs(dx) * 0.1)}" '
                   f'stroke="{g.EDGE}" stroke-width="2" stroke-linecap="round"/>')
    out.append('</g>')

    out.append(flow("M130 274 Q170 292 206 288", dash=14, length=120))
    batt, bb = cabinet(224, 282, 30, 26, 52, screen=False, bars=4, uid="bt")
    out.append(batt)
    out.append(f'<rect x="{f(230)}" y="{f(226)}" width="12" height="5" rx="1.5" fill="{BL}" opacity=".8"/>')
    out.append(flow("M254 292 Q288 302 318 292", dash=14, length=110))

    home, hb = building(348, 250, 44, 44, 40, cols=3, rows=3, inset=7,
                        lit_r=[(0, 0), (0, 1)], lit_l=[(0, 1)],
                        wcols_r=2, wrows_r=1, wcols_l=2, wrows_l=1, wpad=8,
                        uid="og2", array=False, delay="d2")
    out.append(home)

    out += [caption(110, 344, "Array", "GENERATE"),
            caption(228, 344, "Battery", "STORE"),
            caption(348, 344, "Your loads", "DAY OR NIGHT")]
    return svg("offgrid", W, H, "".join(out),
               "Isometric scene: a ground-mounted solar array charging a battery bank which "
               "in turn powers a home after dark",
               view="18 16 404 348")


def ongrid():
    """Self-consumption first, export second — both directions on the same rail."""
    SX, SY = 150, 58
    out = [floor(220, 300, span=200, step=19)]
    out.append(beam(SX, SY, ((104, 220), (188, 210)), cls="sc-beam"))
    out.append(sun(SX, SY, 13))

    home, b = building(146, 258, 60, 54, 46, cols=4, rows=3, inset=7,
                       lit_r=[(0, 0), (0, 2)], lit_l=[(0, 1)],
                       wcols_r=3, wrows_r=1, wcols_l=2, wrows_l=1, wpad=8, uid="og")
    out.append(home)

    out.append(flow("M152 315 H228", dash=14, length=100))
    inv, ib = cabinet(244, 296, 20, 18, 32, screen=True, uid="oi")
    out.append(inv)

    # export runs out to the grid, import runs back — two rails, opposite phase
    out.append(flow("M264 304 H322 V254", dash=13, length=130))
    out.append(f'<path class="sc-track" d="M330 262 V310 H272"/>')
    out.append(f'<path class="sc-flow f3" d="M330 262 V310 H272" stroke-dasharray="10 150" style="--sc-dash:160px"/>')

    out.append(pylon(360, 254, h=76, w=30))
    out.append(f'<path d="M345 232 Q330 238 322 248M375 232 Q392 240 400 252" stroke="{g.EDGE}" '
               f'stroke-width="1.2" fill="none" opacity=".5"/>')

    out += [caption(146, 344, "Your home", "USES SOLAR FIRST"),
            caption(244, 344, "Inverter", "DC → AC"),
            caption(360, 344, "The grid", "EXPORT / IMPORT")]
    return svg("ongrid", W, H, "".join(out),
               "Isometric scene: rooftop solar powering a home through an inverter, with "
               "surplus exported to the grid and shortfall imported back",
               view="18 16 404 348")


def subsidy():
    """Where the central assistance rises, and where it stops."""
    SX, SY = 108, 56
    out = [floor(220, 300, span=200, step=19)]
    out.append(beam(SX, SY, ((70, 208), (154, 196)), cls="sc-beam"))
    out.append(sun(SX, SY, 12))

    home, b = building(112, 250, 54, 50, 42, cols=4, rows=3, inset=7,
                       lit_r=[(0, 0), (0, 2)], lit_l=[(0, 1)],
                       wcols_r=3, wrows_r=1, wcols_l=2, wrows_l=1, wpad=8, uid="sg")
    out.append(home)
    out.append(flow("M116 306 Q168 318 216 306", dash=14, length=140))

    base = 302
    bars = [(238, 46, "1 kW", "₹30k", ""),
            (274, 92, "2 kW", "₹60k", ""),
            (310, 120, "3 kW", "₹78k", ""),
            (346, 120, "5 kW", "₹78k", ""),
            (382, 120, "10 kW", "₹78k", "")]
    out.append(f'<path d="M226 {f(base - 120)} H400" stroke="{BL2}" stroke-width="1" '
               f'stroke-dasharray="4 5" opacity=".45"/>')
    out.append(f'<text class="sc-sublabel" x="400" y="{f(base - 126)}" text-anchor="end">CAP ₹78,000</text>')
    for x, h, lab, val, cls in bars:
        out.append(bar(x, base, 24, h, label=lab, value=val,
                       fill="url(#barGrad)" if h < 120 else "url(#barGrad)",
                       cls="sc-float" if h == 120 else ""))
    out.append(f'<path d="M226 {f(base)} H400" stroke="rgba(143,217,255,.3)" stroke-width="1.2"/>')

    out.append(caption(112, 344, "Your rooftop", "ELIGIBLE RESIDENTIAL"))
    return svg("subsidy", W, H, "".join(out),
               "Isometric scene: a home with rooftop solar beside a bar chart showing central "
               "subsidy rising to a ₹78,000 cap at three kilowatts",
               view="18 16 404 348")


def partner():
    """Your network on one plinth, our execution on the other, projects in between."""
    out = [floor(220, 296, span=200, step=19)]
    out.append(f'<circle cx="220" cy="150" r="128" fill="url(#sunFar)" opacity=".35"/>')

    figure = ("M0 -14a6 6 0 1 1 0 12 6 6 0 0 1 0-12M-11 16v-5a11 11 0 0 1 22 0v5")
    gear = ("M0 -13 3 -11 6 -13 8 -9 12 -9 11 -5 14 -2 11 1 12 5 8 6 6 10 3 8 0 10"
            "-3 8 -6 10 -8 6 -12 5 -11 1 -14 -2 -11 -5 -12 -9 -8 -9 -6 -13 -3 -11Z")

    for x, y, icon, main, sub, delay in ((104, 214, figure, "You", "THE OPPORTUNITY", ""),
                                         (336, 214, gear, "Archer Solar", "THE EXECUTION", "d2")):
        pl, top, near = plinth(x, y, 54, 54, 20)
        out.append(ground_glow(x, y, 54, 54, ("sc-shadow " + delay).strip()))
        out.append(pl)
        out.append(f'<g transform="translate({f(top[0])},{f(top[1] - 26)})">'
                   f'<g class="sc-float {delay}" stroke="{BL2}" stroke-width="2.1" fill="none" '
                   f'stroke-linecap="round" stroke-linejoin="round"><path d="{icon}"/></g></g>')
        out.append(caption(top[0], y + 46, main, sub))

    out.append(flow("M132 196 Q220 156 308 196", dash=16, length=250))
    out.append(flow("M308 214 Q220 174 132 214", dash=16, length=250, cls_extra=" f2"))

    pl, top, near = plinth(220, 282, 62, 62, 16)
    out.append(ground_glow(220, 282, 62, 62, "sc-shadow d1"))
    out.append(pl)
    out.append(f'<g transform="translate({f(top[0])},{f(top[1] - 22)})"><g class="sc-float d1">'
               f'<path d="M-16 12V-5l16-11 16 11v17z" fill="url(#faceR)" stroke="{BL2}" stroke-width="1.7" '
               f'stroke-linejoin="round"/><path d="M-6 12V2h12v10" stroke="{BL2}" stroke-width="1.5" fill="none"/>'
               f'</g></g>')
    out.append(caption(220, 342, "A solar project", "DELIVERED PROPERLY"))
    return svg("partner", W, H, "".join(out),
               "Isometric scene: a partner platform and Archer Solar's platform exchanging "
               "energy, producing a completed solar project between them",
               view="18 132 404 240")


def refer():
    """One introduction, three steps, a reward at the end."""
    out = [floor(220, 292, span=200, step=19)]
    person = "M0 -13a6 6 0 1 1 0 12 6 6 0 0 1 0-12M-11 16v-5a11 11 0 0 1 22 0v5"
    house = "M-13 11V-2l13-10 13 10v13z"
    coin = ("M0 -14a14 14 0 1 1 0 28 14 14 0 0 1 0-28M0 -8v16M5 -4c0-2.2-2.2-3.6-5-3.6"
            "s-5 1.4-5 3.6 2.2 3 5 3.8 5 1.6 5 3.8-2.2 3.6-5 3.6-5-1.4-5-3.6")

    steps = [(88, 218, person, "You refer", "ONE INTRO", ""),
             (220, 240, house, "We deliver", "DESIGN + INSTALL", "d1"),
             (352, 218, coin, "You earn", "REFERRAL REWARD", "d2")]
    for x, y, icon, main, sub, delay in steps:
        pl, top, near = plinth(x, y, 50, 50, 22)
        out.append(ground_glow(x, y, 50, 50, ("sc-shadow " + delay).strip()))
        out.append(pl)
        out.append(f'<g transform="translate({f(top[0])},{f(top[1] - 26)})">'
                   f'<g class="sc-float {delay}" stroke="{BL2}" stroke-width="2.1" fill="none" '
                   f'stroke-linecap="round" stroke-linejoin="round"><path d="{icon}"/></g></g>')
        out.append(caption(top[0], y + 48, main, sub))

    out.append(flow("M126 214 Q176 202 194 226", dash=13, length=100))
    out.append(flow("M250 226 Q288 202 316 214", dash=13, length=100, cls_extra=" f2"))
    return svg("refer", W, H, "".join(out),
               "Isometric scene: three platforms — you refer someone, Archer Solar designs "
               "and installs, and a referral reward comes back to you",
               view="18 134 404 196")


def network():
    """Offices across the state, all on one grid."""
    out = [floor(220, 250, span=210, step=20, cls="sc-floor-strong")]
    out.append(f'<circle cx="220" cy="190" r="150" fill="url(#sunFar)" opacity=".4"/>')

    hub = (220, 236)
    spokes = [(96, 176, "Ahmedabad", 28), (338, 158, "Gandhinagar", 24),
              (104, 288, "Vadodara", 26), (350, 292, "Godhra", 24), (218, 128, "Anand", 20)]

    for x, y, name, h in spokes:
        out.append(f'<path class="sc-track" d="M{f(hub[0])} {f(hub[1])} L{f(x)} {f(y)}"/>')
    for i, (x, y, name, h) in enumerate(spokes):
        out.append(f'<path class="sc-flow{" f2" if i % 3 == 1 else " f3" if i % 3 == 2 else ""}" '
                   f'd="M{f(hub[0])} {f(hub[1])} L{f(x)} {f(y)}" stroke-dasharray="12 200" '
                   f'style="--sc-dash:-210px"/>')

    for i, (x, y, name, h) in enumerate(spokes):
        delay = ["", "d1", "d2", "d1", "d2"][i]
        out.append(ground_glow(x, y, 22, 22, ("sc-shadow " + delay).strip()))
        out.append(f'<g class="sc-float {delay}">')
        b = box_faces(x, y - h, 16, 16, h)
        out += [b["left"], b["right"], b["top"], b["rim"]]
        out.append(f'<circle cx="{f(x)}" cy="{f(y - h - 8)}" r="3" fill="{BL2}"/>')
        out.append('</g>')
        anchor = "middle"
        out.append(f'<text class="sc-label" x="{f(x)}" y="{f(y + 26)}" text-anchor="{anchor}" '
                   f'style="font-size:11px">{name}</text>')

    out.append(f'<circle cx="{f(hub[0])}" cy="{f(hub[1])}" r="30" fill="{BL}" opacity=".14"/>')
    out.append(f'<circle class="sc-ring" cx="{f(hub[0])}" cy="{f(hub[1])}" r="20" fill="none" stroke="{BL2}" stroke-width="1"/>')
    out.append(f'<circle class="sc-ring r2" cx="{f(hub[0])}" cy="{f(hub[1])}" r="20" fill="none" stroke="{BL2}" stroke-width="1"/>')
    hb = box_faces(hub[0], hub[1] - 34, 20, 20, 34)
    out += [hb["left"], hb["right"], hb["top"], hb["rim"]]
    out.append(f'<circle cx="{f(hub[0])}" cy="{f(hub[1] - 44)}" r="4" fill="{BL2}"/>')
    out.append(f'<text class="sc-label" x="{f(hub[0])}" y="{f(hub[1] + 24)}" text-anchor="middle" '
               f'style="font-size:11.5px;fill:#8fdcff">Lunawada</text>')
    return svg("network", W, H, "".join(out),
               "Isometric scene: Archer Solar's offices across Gujarat as illuminated nodes "
               "linked by energy lines to the Lunawada hub",
               view="18 40 404 324")


SCENES = dict(city=city, commercial=commercial, society=society, offgrid=offgrid,
              ongrid=ongrid, subsidy=subsidy, partner=partner, refer=refer, network=network)

if __name__ == "__main__":
    for name, fn in SCENES.items():
        fn()
    print("scenes:", ", ".join(sorted(p.stem for p in g.OUT.glob("*.svg"))))
