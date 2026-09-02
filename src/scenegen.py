#!/usr/bin/env python3
"""Archer Solar — isometric scene generator.

Emits SVG fragments into src/scenes/<name>.svg. Geometry is computed here so
every hero visual across the site shares one projection and one light model.

Dimetric 2:1 projection. Given a box's FRONT-BOTTOM corner at screen (cx, cy)
with width w (to the right), depth d (to the left) and height h:

    front-bottom  F  = (cx,        cy)
    right-bottom  R  = (cx + w,    cy + w/2)
    left-bottom   L  = (cx - d,    cy + d/2)
    back-bottom   B  = (cx + w-d,  cy + (w+d)/2)
    ...and each top corner is the same point raised by h.
"""
import pathlib

OUT = pathlib.Path(__file__).parent / "scenes"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- palette
SKY_HI, SKY_LO = "#1385cd", "#07456b"   # matches the page-hero gradient
FACE_R, FACE_L, FACE_T = "#123f63", "#0b2d49", "#17547f"   # right / left / top
EDGE = "#2a86c9"
BRAND, BRAND_LT = "#21b2ff", "#8fdcff"


def f(n):
    """Trim floats so the markup stays readable."""
    return f"{n:g}"


# ---------------------------------------------------------------- primitives
def box_faces(cx, cy, w, d, h, right="url(#faceR)", left="url(#faceL)", top="url(#faceT)",
              edge="rgba(143,217,255,.20)", ew=0.8):
    """Three visible faces of an isometric box, painter-ordered.

    In this projection (screenX = ix-iy, screenY = (ix+iy)/2 - iz) the corner
    at local (w,d,0) projects LOWEST, so it is the near corner and the two
    visible walls hang off the FRONT edges of the roof, not the back ones.

    Faces are filled with gradients rather than flat colour so each reads as a
    lit surface: roof catches the sky, right wall is key-lit, left falls off.
    A bright rim along the two front roof edges is what sells the volume."""
    N  = (cx,             cy)                      # far corner (0,0,0)
    R  = (cx + w,         cy + w / 2)              # right corner (w,0,0)
    L  = (cx - d,         cy + d / 2)              # left corner  (0,d,0)
    F  = (cx + w - d,     cy + (w + d) / 2)        # near corner  (w,d,0)
    TN = (N[0], N[1] - h)
    TR = (R[0], R[1] - h)
    TL = (L[0], L[1] - h)
    TF = (F[0], F[1] - h)

    def poly(pts, fill):
        s = " ".join(f"{f(x)},{f(y)}" for x, y in pts)
        return (f'<polygon points="{s}" fill="{fill}" stroke="{edge}" '
                f'stroke-width="{ew}" stroke-linejoin="round"/>')

    rim = (f'<path d="M{f(TF[0])} {f(TF[1])}L{f(TR[0])} {f(TR[1])}'
           f'M{f(TF[0])} {f(TF[1])}L{f(TL[0])} {f(TL[1])}" '
           f'stroke="{BRAND_LT}" stroke-width="1.1" opacity=".5" fill="none" stroke-linecap="round"/>')
    front = (f'<path d="M{f(F[0])} {f(F[1])}L{f(TF[0])} {f(TF[1])}" stroke="{BRAND_LT}" '
             f'stroke-width="0.9" opacity=".3" fill="none"/>')

    return {
        "right": poly([R, F, TF, TR], right),   # the x = w wall
        "left":  poly([L, F, TF, TL], left),    # the y = d wall
        "top":   poly([TN, TR, TF, TL], top),
        "rim": rim,
        "front": front,
        "corners": dict(N=N, R=R, L=L, F=F, TN=TN, TR=TR, TL=TL, TF=TF),
        "near": F,
        "top_center": (cx + (w - d) / 2, cy + (w + d) / 4 - h),
    }


def face_group(cx, cy, w, d, h, face, body):
    """Wrap local-space markup in the matrix for one visible face.

    Local coordinates are (across, up-from-base) for the walls, so a rect drawn
    at y = 0 sits on the ground and y = h reaches the roofline.
    """
    if face == "top":
        m = f"translate({f(cx)},{f(cy - h)}) matrix(1,0.5,-1,0.5,0,0)"
    elif face == "right":          # x = w wall, spans the depth d, faces lower-right
        m = f"translate({f(cx + w)},{f(cy + w / 2)}) matrix(-1,0.5,0,-1,0,0)"
    else:                          # y = d wall, spans the width w, faces lower-left
        m = f"translate({f(cx - d)},{f(cy + d / 2)}) matrix(1,0.5,0,-1,0,0)"
    return f'<g transform="{m}">{body}</g>'


def solar_array(cx, cy, w, d, h, inset=6, cols=4, rows=4, lift=3, sheen_cls="sc-sheen", uid="a"):
    """A photovoltaic array sitting on the top face, with cell grid and sheen."""
    x0, y0 = inset, inset
    pw, ph = w - inset * 2, d - inset * 2
    body = [f'<clipPath id="clip{uid}"><rect x="{f(x0)}" y="{f(y0)}" width="{f(pw)}" height="{f(ph)}" rx="1"/></clipPath>']
    # glass
    body.append(f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(pw)}" height="{f(ph)}" rx="1" fill="url(#pvGlass)"/>')
    # cell grid
    lines = []
    for i in range(1, cols):
        x = x0 + pw * i / cols
        lines.append(f'M{f(x)} {f(y0)}V{f(y0 + ph)}')
    for i in range(1, rows):
        y = y0 + ph * i / rows
        lines.append(f'M{f(x0)} {f(y)}H{f(x0 + pw)}')
    body.append(f'<path d="{"".join(lines)}" stroke="{BRAND_LT}" stroke-width="0.55" '
                f'opacity="0.34" fill="none" vector-effect="non-scaling-stroke"/>')
    # sheen sweeps diagonally across the array, clipped to it
    body.append(f'<g clip-path="url(#clip{uid})"><rect class="{sheen_cls}" x="{f(x0 - 10)}" y="{f(y0 - 10)}" '
                f'width="{f(pw * 0.42)}" height="{f(ph + 20)}" fill="url(#pvSheen)"/></g>')
    # frame
    body.append(f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(pw)}" height="{f(ph)}" rx="1" fill="none" '
                f'stroke="{BRAND}" stroke-width="0.9" opacity="0.75" vector-effect="non-scaling-stroke"/>')
    return face_group(cx, cy, w, d, h + lift, "top", "".join(body))


def window_grid(cx, cy, w, d, h, face, cols, rows, pad=5, lit=(), uid="w"):
    """Window openings on a vertical wall. Local y is measured up from the base.

    `w` and `d` are the box dimensions; the wall's own span is picked from them.
    """
    span = d if face == "right" else w
    cw = (span - pad * (cols + 1)) / cols
    ch = (h - pad * (rows + 1)) / rows
    out = []
    for r in range(rows):
        for c in range(cols):
            x = pad + c * (cw + pad)
            y = pad + r * (ch + ch * 0 + pad) + r * 0
            y = pad + r * (ch + pad)
            cls = ""
            if (r, c) in lit:
                cls = f' class="sc-lit l{((r + c) % 3) + 1}"'
            op = 0.5 if (r, c) in lit else 0.26
            out.append(f'<rect{cls} x="{f(x)}" y="{f(y)}" width="{f(cw)}" height="{f(ch)}" rx="0.8" '
                       f'fill="{BRAND}" opacity="{op}"/>')
    return face_group(cx, cy, w, d, 0, face, "".join(out))


def ground_glow(cx, cy, w, d, cls="sc-shadow"):
    """Soft contact glow beneath a building."""
    rx = (w + d) * 0.60
    ry = rx * 0.32
    return (f'<ellipse class="{cls}" cx="{f(cx + (w - d) / 2)}" cy="{f(cy + (w + d) / 4 + 4)}" '
            f'rx="{f(rx)}" ry="{f(ry)}" fill="url(#groundGlow)"/>')


def sun(x, y, core=15):
    return f'''<g>
      <circle cx="{f(x)}" cy="{f(y)}" r="{f(core * 5.6)}" fill="url(#sunFar)"/>
      <circle class="sc-halo" cx="{f(x)}" cy="{f(y)}" r="{f(core * 2.9)}" fill="url(#sunNear)"/>
      <g class="sc-corona"><path d="{rays(x, y, core * 1.75, core * 3.4, 18)}" stroke="{BRAND_LT}" stroke-width="1" opacity=".3" fill="none" stroke-linecap="round"/></g>
      <g class="sc-corona-2"><path d="{rays(x, y, core * 1.5, core * 2.3, 6, 0.26)}" stroke="#fff" stroke-width="1.4" opacity=".2" fill="none" stroke-linecap="round"/></g>
      <circle class="sc-ring" cx="{f(x)}" cy="{f(y)}" r="{f(core * 1.6)}" fill="none" stroke="{BRAND_LT}" stroke-width="1" opacity="0"/>
      <circle class="sc-ring r2" cx="{f(x)}" cy="{f(y)}" r="{f(core * 1.6)}" fill="none" stroke="{BRAND_LT}" stroke-width="1" opacity="0"/>
      <circle class="sc-ring r3" cx="{f(x)}" cy="{f(y)}" r="{f(core * 1.6)}" fill="none" stroke="{BRAND_LT}" stroke-width="1" opacity="0"/>
      <circle cx="{f(x)}" cy="{f(y)}" r="{f(core)}" fill="url(#sunCore)"/>
      <circle cx="{f(x - core * 0.28)}" cy="{f(y - core * 0.32)}" r="{f(core * 0.34)}" fill="#fff" opacity=".55"/>
    </g>'''


def rays(x, y, r0, r1, count, phase=0.0):
    """Thin radial light rays — a corona, not a starburst."""
    import math
    parts = []
    step = math.tau / count
    for i in range(count):
        a = i * step + phase
        parts.append(f"M{f(x + math.cos(a) * r0)} {f(y + math.sin(a) * r0)}"
                     f"L{f(x + math.cos(a) * r1)} {f(y + math.sin(a) * r1)}")
    return "".join(parts)


def beam(sx, sy, pts, cls="sc-beam"):
    """A soft cone of light from the sun down onto a surface."""
    a, b = pts
    return (f'<polygon class="{cls}" points="{f(sx - 7)},{f(sy + 6)} {f(sx + 7)},{f(sy + 6)} '
            f'{f(b[0])},{f(b[1])} {f(a[0])},{f(a[1])}" fill="url(#beamGrad)"/>')


def flow(d, dash=16, gap=None, length=380, cls_extra=""):
    """A track plus three staggered travelling pulses along the same path."""
    gap = gap if gap is not None else length - dash
    out = [f'<path class="sc-track" d="{d}"/>']
    for i, extra in enumerate(("", " f2", " f3")):
        out.append(f'<path class="sc-flow{extra}{cls_extra}" d="{d}" '
                   f'stroke-dasharray="{dash} {gap}" style="--sc-dash:-{length}px"/>')
    return "".join(out)


def floor(cx, cy, span=170, step=17, cls=""):
    """Isometric ground grid, masked to fade at the edges."""
    lines = []
    n = int(span / step)
    for i in range(-n, n + 1):
        p = i * step
        lines.append(f'M{f(p)} {f(-span)}V{f(span)}')
        lines.append(f'M{f(-span)} {f(p)}H{f(span)}')
    return (f'<g class="{cls}" mask="url(#floorFade)" transform="translate({f(cx)},{f(cy)}) matrix(1,0.5,-1,0.5,0,0)">'
            f'<path d="{"".join(lines)}" stroke="{BRAND}" stroke-width="0.5" opacity="0.14" fill="none" '
            f'vector-effect="non-scaling-stroke"/></g>')



def plinth(cx, cy, w, d, h=7):
    """A low isometric platform for a node to stand on."""
    b = box_faces(cx, cy, w, d, h, right="url(#plinthR)", left="url(#plinthL)",
                  top="url(#plinthT)", edge="rgba(143,217,255,.26)", ew=0.8)
    return b["left"] + b["right"] + b["top"] + b["rim"], b["top_center"], b["near"]


def cabinet(cx, cy, w, d, h, *, screen=True, bars=0, uid="cab"):
    """An equipment enclosure — inverter, battery or meter, depending on face detail."""
    b = box_faces(cx, cy, w, d, h)
    parts = [ground_glow(cx, cy, w, d), b["left"], b["right"], b["top"]]
    if screen:
        parts.append(face_group(cx, cy, w, d, 0, "right",
            f'<rect x="{f(d * 0.18)}" y="{f(h * 0.52)}" width="{f(d * 0.64)}" height="{f(h * 0.3)}" rx="1.5" '
            f'fill="{BRAND}" opacity=".5"/>'
            f'<path d="M{f(d * 0.22)} {f(h * 0.36)}H{f(d * 0.7)}M{f(d * 0.22)} {f(h * 0.26)}H{f(d * 0.55)}" '
            f'stroke="{BRAND_LT}" stroke-width="1.1" opacity=".5" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'))
    if bars:
        seg = []
        for i in range(bars):
            y = h * 0.16 + i * (h * 0.66 / bars)
            op = 0.9 - i * (0.55 / max(bars - 1, 1))
            cls = f' class="sc-lit l{(i % 3) + 1}"' if i == bars - 1 else ""
            seg.append(f'<rect{cls} x="{f(d * 0.16)}" y="{f(y)}" width="{f(d * 0.68)}" '
                       f'height="{f(h * 0.1)}" rx="1" fill="{BRAND}" opacity="{op:.2f}"/>')
        parts.append(face_group(cx, cy, w, d, 0, "right", "".join(seg)))
    parts += [b["front"], b["rim"]]
    return "".join(parts), b


def pylon(x, y, h=64, w=26):
    """A transmission tower, drawn in elevation — the grid never reads as isometric."""
    hw = w / 2
    return (f'<g stroke="{EDGE}" stroke-width="1.5" fill="none" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="M{f(x - hw)} {f(y)}L{f(x)} {f(y - h)}L{f(x + hw)} {f(y)}"/>'
            f'<path d="M{f(x - hw * 0.78)} {f(y - h * 0.22)}H{f(x + hw * 0.78)}'
            f'M{f(x - hw * 0.54)} {f(y - h * 0.46)}H{f(x + hw * 0.54)}'
            f'M{f(x - hw * 0.3)} {f(y - h * 0.7)}H{f(x + hw * 0.3)}"/>'
            f'<path d="M{f(x - hw * 0.9)} {f(y - h * 0.86)}H{f(x + hw * 0.9)}"/>'
            f'<path d="M{f(x - hw * 0.62)} {f(y - h * 0.05)}L{f(x + hw * 0.62)} {f(y - h * 0.34)}'
            f'M{f(x + hw * 0.62)} {f(y - h * 0.05)}L{f(x - hw * 0.62)} {f(y - h * 0.34)}" opacity=".55"/>'
            f'</g>'
            f'<g fill="{BRAND_LT}" opacity=".8">'
            f'<circle cx="{f(x - hw * 0.9)}" cy="{f(y - h * 0.86)}" r="2"/>'
            f'<circle cx="{f(x + hw * 0.9)}" cy="{f(y - h * 0.86)}" r="2"/></g>')


def bar(x, ybase, w, h, *, fill="url(#barGrad)", cls="", label=None, value=None):
    """A vertical value bar for the subsidy scene."""
    out = [f'<rect class="{cls}" x="{f(x)}" y="{f(ybase - h)}" width="{f(w)}" height="{f(h)}" rx="3" fill="{fill}"/>']
    if value:
        out.append(f'<text class="sc-label" x="{f(x + w / 2)}" y="{f(ybase - h - 9)}" '
                   f'text-anchor="middle" style="font-size:11px">{value}</text>')
    if label:
        out.append(f'<text class="sc-sublabel" x="{f(x + w / 2)}" y="{f(ybase + 15)}" '
                   f'text-anchor="middle">{label}</text>')
    return "".join(out)


# ---------------------------------------------------------------- shared defs
def defs(w, h, extra=""):
    return f'''<defs>
  <linearGradient id="faceT" x1="0" y1="0" x2="0.6" y2="1">
    <stop offset="0%" stop-color="#256d9f"/><stop offset="100%" stop-color="#164e79"/>
  </linearGradient>
  <linearGradient id="faceR" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#164e79"/><stop offset="100%" stop-color="#0d3455"/>
  </linearGradient>
  <linearGradient id="faceL" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#0d3455"/><stop offset="100%" stop-color="#082238"/>
  </linearGradient>
  <linearGradient id="plinthT" x1="0" y1="0" x2="0.6" y2="1">
    <stop offset="0%" stop-color="#1d5f8f"/><stop offset="100%" stop-color="#123f63"/>
  </linearGradient>
  <linearGradient id="plinthR" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#123f63"/><stop offset="100%" stop-color="#0a2b45"/>
  </linearGradient>
  <linearGradient id="plinthL" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#0a2b45"/><stop offset="100%" stop-color="#061c30"/>
  </linearGradient>
  <linearGradient id="barGrad" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="#0c93e0"/><stop offset="100%" stop-color="#8fdcff"/>
  </linearGradient>
  <linearGradient id="pvGlass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#2f7fbe"/><stop offset="48%" stop-color="#14456d"/><stop offset="100%" stop-color="#0a2c48"/>
  </linearGradient>
  <linearGradient id="pvSheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#fff" stop-opacity="0"/><stop offset="50%" stop-color="#cdefff" stop-opacity=".72"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="sunFar"><stop offset="0%" stop-color="{BRAND}" stop-opacity=".42"/><stop offset="55%" stop-color="{BRAND}" stop-opacity=".1"/><stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/></radialGradient>
  <radialGradient id="sunNear"><stop offset="0%" stop-color="{BRAND_LT}" stop-opacity=".55"/><stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/></radialGradient>
  <radialGradient id="sunCore"><stop offset="0%" stop-color="#fff"/><stop offset="42%" stop-color="{BRAND_LT}"/><stop offset="100%" stop-color="{BRAND}"/></radialGradient>
  <linearGradient id="beamGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{BRAND_LT}" stop-opacity=".5"/><stop offset="65%" stop-color="{BRAND}" stop-opacity=".14"/><stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="scFlowGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{BRAND}" stop-opacity="0"/><stop offset="50%" stop-color="#dff4ff"/><stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="groundGlow"><stop offset="0%" stop-color="{BRAND}" stop-opacity=".34"/><stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/></radialGradient>
  <radialGradient id="vignette" cx="50%" cy="34%" r="76%">
    <stop offset="0%" stop-color="{SKY_HI}" stop-opacity=".55"/><stop offset="100%" stop-color="{SKY_LO}" stop-opacity="0"/>
  </radialGradient>
  <filter id="scGlowSoft" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <mask id="floorFade">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#floorFadeGrad)"/>
  </mask>
  <radialGradient id="floorFadeGrad" cx="50%" cy="60%" r="55%">
    <stop offset="0%" stop-color="#fff"/><stop offset="70%" stop-color="#fff" stop-opacity=".35"/><stop offset="100%" stop-color="#000"/>
  </radialGradient>
  {extra}
</defs>'''


def svg(name, w, h, body, label, view=None):
    vb = view or f"0 0 {w} {h}"
    vx, vy, vw, vh = (float(t) for t in vb.split())
    doc = (f'<svg class="scene" viewBox="{vb}" role="img" aria-label="{label}">'
           f'{defs(w, h)}'
           f'<rect x="{f(vx)}" y="{f(vy)}" width="{f(vw)}" height="{f(vh)}" fill="url(#vignette)"/>'
           f'{body}</svg>')
    (OUT / f"{name}.svg").write_text(doc, encoding="utf-8")
    return doc
