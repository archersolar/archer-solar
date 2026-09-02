#!/usr/bin/env python3
"""Archer Solar — 3D glass icon generator.

Emits SVG spot illustrations into src/glass/. The look is built in layers,
in this order, because the order is what sells the depth:

  1. contact shadow on the ground
  2. BACK half of the orbit ring          <- passes behind the object
  3. the body: gradient fill, rim light, clipped specular highlight
  4. surface detail in translucent white
  5. FRONT half of the orbit ring + badge ticks
  6. sparkles

Splitting the ring around the body is the whole trick. Everything else is
gradients. Palette is the brand blue only.
"""
import math, pathlib

OUT = pathlib.Path(__file__).parent / "glass"
OUT.mkdir(exist_ok=True)

BOX = 120


def f(n):
    return f"{n:g}"


# ---------------------------------------------------------------- orbit ring
def ring_points(cx, cy, rx, ry, tilt, t0, t1, steps=18):
    """Sample a rotated ellipse between two angles."""
    th = math.radians(tilt)
    pts = []
    for i in range(steps + 1):
        t = math.radians(t0 + (t1 - t0) * i / steps)
        x = cx + rx * math.cos(t) * math.cos(th) - ry * math.sin(t) * math.sin(th)
        y = cy + rx * math.cos(t) * math.sin(th) + ry * math.sin(t) * math.cos(th)
        pts.append((round(x, 1), round(y, 1)))
    return pts


def ring_path(cx, cy, rx, ry, tilt, t0, t1):
    pts = ring_points(cx, cy, rx, ry, tilt, t0, t1)
    d = f"M{f(pts[0][0])} {f(pts[0][1])}" + "".join(f"L{f(x)} {f(y)}" for x, y in pts[1:])
    return d


def ring_point(cx, cy, rx, ry, tilt, deg):
    """A single point on the ring — used to seat the badge ticks."""
    th, t = math.radians(tilt), math.radians(deg)
    return (cx + rx * math.cos(t) * math.cos(th) - ry * math.sin(t) * math.sin(th),
            cy + rx * math.cos(t) * math.sin(th) + ry * math.sin(t) * math.cos(th))


def badge(uid, x, y, path_d, idx, r=7.5):
    """A tick capsule that travels the ring.

    Children sit at the local origin so `offset-path` can carry the group along
    the ellipse. `--bx/--by` hold the static position for browsers without
    offset-path, applied as a plain translate in CSS.
    """
    return (f'<g class="gi-badge b{idx}" style="--bx:{f(x)}px;--by:{f(y)}px;'
            f"offset-path:path('{path_d}')\">"
            f'<circle r="{f(r + 2.5)}" fill="#21b2ff" opacity=".22"/>'
            f'<circle r="{f(r)}" fill="url(#giBadge{uid})"/>'
            f'<path d="M{f(-r * .42)} {f(r * .04)}l{f(r * .3)} {f(r * .32)}l{f(r * .58)} {f(-r * .62)}" '
            f'stroke="#fff" stroke-width="1.7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'</g>')


def spark(x, y, s=5, delay=""):
    """A four-point twinkle."""
    cls = f' class="gi-spark{delay}"' if delay else ' class="gi-spark"'
    return (f'<path{cls} d="M{f(x)} {f(y - s)}Q{f(x)} {f(y)} {f(x + s)} {f(y)}'
            f'Q{f(x)} {f(y)} {f(x)} {f(y + s)}Q{f(x)} {f(y)} {f(x - s)} {f(y)}'
            f'Q{f(x)} {f(y)} {f(x)} {f(y - s)}Z" fill="#cdefff"/>')


# ---------------------------------------------------------------- shared defs
def defs(uid, clip_path):
    """clip_path scopes the specular highlight to the icon's silhouette."""
    return f'''<defs>
  <linearGradient id="giBody{uid}" x1="0.12" y1="0.02" x2="0.85" y2="1">
    <stop offset="0%" stop-color="#d6efff"/>
    <stop offset="28%" stop-color="#8ed3fb"/>
    <stop offset="62%" stop-color="#3ea9f0"/>
    <stop offset="100%" stop-color="#1478c4"/>
  </linearGradient>
  <linearGradient id="giRim{uid}" x1="0" y1="0" x2="0.7" y2="1">
    <stop offset="0%" stop-color="#ffffff" stop-opacity=".95"/>
    <stop offset="42%" stop-color="#bfe6ff" stop-opacity=".45"/>
    <stop offset="100%" stop-color="#0e6bb0" stop-opacity=".5"/>
  </linearGradient>
  <linearGradient id="giFace{uid}" x1="0" y1="0" x2="0.4" y2="1">
    <stop offset="0%" stop-color="#ffffff" stop-opacity=".97"/>
    <stop offset="100%" stop-color="#eaf7ff" stop-opacity=".76"/>
  </linearGradient>
  <linearGradient id="giRingG{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#8fdcff"/><stop offset="50%" stop-color="#21b2ff"/><stop offset="100%" stop-color="#8fdcff"/>
  </linearGradient>
  <radialGradient id="giBadge{uid}" cx="0.35" cy="0.3">
    <stop offset="0%" stop-color="#7fd4ff"/><stop offset="100%" stop-color="#0f8ad6"/>
  </radialGradient>
  <radialGradient id="giGlow{uid}">
    <stop offset="0%" stop-color="#21b2ff" stop-opacity=".38"/>
    <stop offset="100%" stop-color="#21b2ff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="giShadow{uid}">
    <stop offset="0%" stop-color="#0a4f80" stop-opacity=".34"/>
    <stop offset="100%" stop-color="#0a4f80" stop-opacity="0"/>
  </radialGradient>
  <filter id="giSoft{uid}" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="4.2"/>
  </filter>
  <clipPath id="giClip{uid}"><path d="{clip_path}"/></clipPath>
</defs>'''


def build(name, body_path, detail="", *, spec, ring=(60, 62, 50, 19, -20),
          badges=(20, 155, 285), sparks=((100, 22, 5), (18, 90, 4), (104, 96, 3.4)),
          label="", glow=(60, 58, 54)):
    """Assemble one icon."""
    uid = "".join(c for c in name if c.isalnum())
    cx, cy, rx, ry, tilt = ring
    gx, gy, gr = glow

    out = [f'<svg class="gi" viewBox="0 0 {BOX} {BOX}" role="img" aria-label="{label or name}">']
    out.append(defs(uid, body_path))

    # 1 · ambient glow + contact shadow
    out.append(f'<circle cx="{f(gx)}" cy="{f(gy)}" r="{f(gr)}" fill="url(#giGlow{uid})"/>')
    out.append(f'<ellipse class="gi-shadow" cx="60" cy="106" rx="30" ry="7" fill="url(#giShadow{uid})"/>')

    # 2 · orbit, back half
    out.append(f'<g class="gi-orbit"><path d="{ring_path(cx, cy, rx, ry, tilt, 180, 360)}" '
               f'fill="none" stroke="url(#giRingG{uid})" stroke-width="3" stroke-linecap="round" opacity=".42"/></g>')

    # 3 · body
    out.append('<g class="gi-body">')
    out.append(f'<path d="{body_path}" fill="url(#giBody{uid})"/>')
    out.append(f'<g clip-path="url(#giClip{uid})">'
               f'<ellipse class="gi-spec" cx="{f(spec[0])}" cy="{f(spec[1])}" rx="{f(spec[2])}" ry="{f(spec[3])}" '
               f'fill="#ffffff" opacity=".5" filter="url(#giSoft{uid})"/></g>')
    out.append(f'<path d="{body_path}" fill="none" stroke="url(#giRim{uid})" stroke-width="2.2" '
               f'stroke-linejoin="round"/>')
    if detail:
        engraved = detail.replace(f"url(#giFace{uid})", "#0a5389")
        out.append(f'<g fill="#0a5389" opacity=".26" transform="translate(0,2.2)">{engraved}</g>')
        out.append(f'<g fill="url(#giFace{uid})">{detail}</g>')
    out.append('</g>')

    # 4 · orbit, front half + badges
    out.append(f'<g class="gi-orbit"><path d="{ring_path(cx, cy, rx, ry, tilt, 0, 180)}" '
               f'fill="none" stroke="url(#giRingG{uid})" stroke-width="3.4" stroke-linecap="round"/></g>')
    orbit_d = ring_path(cx, cy, rx, ry, tilt, 0, 360)
    for i, deg in enumerate(badges):
        bx, by = ring_point(cx, cy, rx, ry, tilt, deg)
        out.append(badge(uid, bx, by, orbit_d, i))

    # 5 · sparkles
    for i, (sx, sy, ss) in enumerate(sparks):
        out.append(spark(sx, sy, ss, delay=f" s{i}" if i else ""))

    out.append("</svg>")
    doc = "".join(out)
    (OUT / f"{name}.svg").write_text(doc, encoding="utf-8")
    return doc


# ---------------------------------------------------------------- the set
def all_icons():
    R = 4  # corner radius shorthand not used directly; paths are explicit

    build("application",
          "M32 26a9 9 0 0 1 9-9h29l20 20v52a9 9 0 0 1-9 9H41a9 9 0 0 1-9-9z",
          detail=('<path d="M70 17v13a7 7 0 0 0 7 7h13z" opacity=".55"/>'
                  '<circle cx="60" cy="46" r="9.5"/>'
                  '<path d="M46 68a14 14 0 0 1 28 0z"/>'
                  '<rect x="43" y="76" width="34" height="6.5" rx="3.25"/>'
                  '<rect x="43" y="87" width="24" height="6.5" rx="3.25"/>'),
          spec=(44, 30, 20, 13), label="Application document")

    build("rupee",
          "M60 22a34 34 0 1 1 0 68 34 34 0 0 1 0-68z",
          detail=('<path d="M48 40h24M48 50h24M66 40c0 9-7 10-16 10l17 20" '
                  'stroke="url(#giFacerupee)" stroke-width="5" fill="none" '
                  'stroke-linecap="round" stroke-linejoin="round"/>'),
          spec=(46, 36, 18, 12), ring=(60, 58, 48, 18, -18), label="Subsidy amount")

    build("home",
          "M60 18 100 52v38a8 8 0 0 1-8 8H28a8 8 0 0 1-8-8V52z",
          detail=('<rect x="50" y="66" width="20" height="32" rx="3"/>'
                  '<rect x="30" y="60" width="13" height="13" rx="2.5" opacity=".7"/>'
                  '<rect x="77" y="60" width="13" height="13" rx="2.5" opacity=".7"/>'),
          spec=(42, 36, 20, 13), ring=(60, 66, 52, 19, -16), label="Your home")

    build("panel",
          "M24 40h72a6 6 0 0 1 6 6v34a6 6 0 0 1-6 6H24a6 6 0 0 1-6-6V46a6 6 0 0 1 6-6z",
          detail=('<path d="M42 40v46M60 40v46M78 40v46M18 63h84" stroke="url(#giFacepanel)" '
                  'stroke-width="2.4" fill="none" opacity=".8"/>'
                  '<rect x="55" y="86" width="10" height="14" rx="2"/>'),
          spec=(40, 48, 22, 11), ring=(60, 63, 52, 18, -14), label="Solar panel")

    build("bank",
          # full silhouette — roof, colonnade block and plinth as one body,
          # otherwise the roof alone reads as a hat
          "M60 18 106 47v8H14v-8zM22 60h76v28H22zM12 93h96v11H12z",
          detail=('<rect x="30" y="64" width="10" height="20" rx="2.5"/>'
                  '<rect x="47" y="64" width="10" height="20" rx="2.5"/>'
                  '<rect x="64" y="64" width="10" height="20" rx="2.5"/>'
                  '<rect x="81" y="64" width="10" height="20" rx="2.5"/>'
                  '<circle cx="60" cy="38" r="6" opacity=".8"/>'),
          spec=(42, 32, 20, 10), ring=(60, 68, 53, 19, -15), label="Bank account")

    build("shield",
          "M60 16 98 29v29c0 24-17 37-38 45-21-8-38-21-38-45V29z",
          detail=('<path d="M45 60l11 11 21-22" stroke="url(#giFaceshield)" stroke-width="7" '
                  'fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
          spec=(44, 32, 19, 13), ring=(60, 62, 50, 18, -18), label="Eligibility verified")

    build("idcard",
          "M18 30a8 8 0 0 1 8-8h68a8 8 0 0 1 8 8v52a8 8 0 0 1-8 8H26a8 8 0 0 1-8-8z",
          detail=('<circle cx="43" cy="48" r="10"/>'
                  '<path d="M30 72a13 13 0 0 1 26 0z"/>'
                  '<rect x="64" y="42" width="28" height="6" rx="3"/>'
                  '<rect x="64" y="54" width="28" height="6" rx="3"/>'
                  '<rect x="64" y="66" width="18" height="6" rx="3"/>'),
          spec=(36, 34, 20, 11), ring=(60, 60, 52, 18, -14), label="Identity document")

    build("calendar",
          "M22 34a8 8 0 0 1 8-8h60a8 8 0 0 1 8 8v54a8 8 0 0 1-8 8H30a8 8 0 0 1-8-8z",
          detail=('<rect x="22" y="26" width="76" height="18" rx="8" opacity=".72"/>'
                  '<rect x="38" y="16" width="7" height="18" rx="3.5"/>'
                  '<rect x="75" y="16" width="7" height="18" rx="3.5"/>'
                  '<circle cx="40" cy="60" r="4.5"/><circle cx="60" cy="60" r="4.5"/>'
                  '<circle cx="80" cy="60" r="4.5"/><circle cx="40" cy="78" r="4.5"/>'
                  '<circle cx="60" cy="78" r="4.5"/>'),
          spec=(38, 38, 20, 11), ring=(60, 64, 52, 19, -15), label="Scheme timeline")

    build("bolt",
          "M75 12 30 67h24l-6 41 43-58H63z",
          detail="", spec=(50, 30, 15, 12), ring=(60, 60, 46, 18, -20), label="Electricity")

    build("meter",
          "M60 20a38 38 0 1 1 0 76 38 38 0 0 1 0-76z",
          detail=('<path d="M36 70a28 28 0 1 1 48 0" stroke="url(#giFacemeter)" stroke-width="6" '
                  'fill="none" stroke-linecap="round"/>'
                  '<path d="M60 62 74 46" stroke="url(#giFacemeter)" stroke-width="6" fill="none" stroke-linecap="round"/>'
                  '<circle cx="60" cy="64" r="6"/>'),
          spec=(44, 36, 19, 12), ring=(60, 60, 50, 18, -18), label="Metered output")

    return sorted(p.stem for p in OUT.glob("*.svg"))


if __name__ == "__main__":
    print("glass icons:", ", ".join(all_icons()))
