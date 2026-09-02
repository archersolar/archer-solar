#!/usr/bin/env python3
"""Markup for the interactive widgets. Geometry here must match js/interactive.js."""
import math

BRAND, BRAND2, LIGHT, INK, SOFT, FAINT, LINE = "#21b2ff", "#0c93e0", "#8fdcff", "#0a1f2e", "#4d6274", "#8a9dac", "#e2edf3"


def f(n): return f"{n:g}"


def sunpath():
    CX, CY, RX, RY = 360, 262, 292, 186
    BASE, TOP, X0, X1 = 262, 96, 68, 652
    pts = []
    for i in range(61):
        a = math.pi + math.pi * i / 60
        pts.append((CX + RX * math.cos(a), CY + RY * math.sin(a)))
    arc = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    ticks = ""
    for h, lab in ((6.5, "sunrise"), (12.5, "noon"), (18.5, "sunset")):
        x = X0 + (X1 - X0) * (h - 5) / 14
        ticks += (f'<line x1="{f(x)}" y1="{TOP-14}" x2="{f(x)}" y2="{BASE}" stroke="{LINE}" stroke-width="1"/>'
                  f'<text x="{f(x)}" y="{BASE+22}" font-family="IBM Plex Mono,monospace" font-size="10.5" '
                  f'font-weight="700" fill="{FAINT}" text-anchor="middle">{lab}</text>')
    return f'''<div class="wx sunpath" data-sunpath>
  <div class="wx-head"><b>Where the day's generation actually comes from</b><span>drag the slider</span></div>
  <svg viewBox="0 0 720 300" role="img" aria-label="A sun tracking across an arc above a curve of relative solar output through the day">
    <defs>
      <linearGradient id="spArea" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="{BRAND}" stop-opacity=".42"/>
        <stop offset="100%" stop-color="{BRAND}" stop-opacity=".02"/>
      </linearGradient>
      <radialGradient id="spGlow"><stop offset="0%" stop-color="{BRAND}" stop-opacity=".85"/>
        <stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/></radialGradient>
      <clipPath id="spClip"><rect data-sp-fill x="{X0}" y="0" width="0" height="300"/></clipPath>
    </defs>
    {ticks}
    <path d="{arc}" fill="none" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4 6"/>
    <path data-sp-curve d="" fill="url(#spArea)" opacity=".35"/>
    <g clip-path="url(#spClip)"><path data-sp-curve2 d="" fill="none"/></g>
    <line x1="{X0}" y1="{BASE}" x2="{X1}" y2="{BASE}" stroke="{LINE}" stroke-width="1.5"/>
    <line data-sp-mark x1="360" y1="{BASE}" x2="360" y2="{TOP}" stroke="{BRAND}" stroke-width="2" stroke-dasharray="3 4" opacity=".7"/>
    <circle data-sp-beam cx="360" cy="96" r="46" fill="url(#spGlow)" opacity=".5"/>
    <circle data-sp-sun cx="360" cy="96" r="15" fill="{BRAND}"/>
    <circle data-sp-sun2 cx="356" cy="92" r="5" fill="#fff" opacity=".55"/>
  </svg>
  <div class="wx-read">
    <b data-sp-time>12:30</b><span data-sp-out>100% of peak</span>
    <em data-sp-note></em>
  </div>
  <input type="range" data-sp-slider min="5" max="19" step="0.25" value="12.5" aria-label="Time of day">
  <p class="wx-note">Relative output through a clear day — the shape, not a kWh figure. Where your
  consumption sits against this curve is what decides how much of your bill solar can offset.</p>
</div>'''


def orient():
    ring = ""
    for lab, deg in (("N", 0), ("E", 90), ("S", 180), ("W", 270)):
        a = math.radians(deg - 90)
        x, y = 90 + 74 * math.cos(a), 90 + 74 * math.sin(a)
        ring += (f'<text x="{x:.1f}" y="{y+4:.1f}" font-family="IBM Plex Mono,monospace" font-size="12" '
                 f'font-weight="700" fill="{FAINT}" text-anchor="middle">{lab}</text>')
    az = "".join(f'<button class="or-btn" type="button" data-or-az="{d}">{d}</button>'
                 for d in ("NW", "N", "NE", "E", "SE", "S", "SW", "W"))
    sh = "".join(f'<button class="or-shade" type="button" data-or-shade="{k}">{v}</button>'
                 for k, v in (("none", "None"), ("light", "Light"), ("moderate", "Moderate"), ("heavy", "Heavy")))
    return f'''<div class="wx orient" data-orient>
  <div class="wx-head"><b>Which way does your roof face?</b><span>indicative yield</span></div>
  <div class="orient-grid">
    <div class="compass">
      <svg viewBox="0 0 180 180" role="img" aria-label="Compass showing the selected array orientation">
        <circle cx="90" cy="90" r="60" fill="{'#f6fbfd'}" stroke="{LINE}" stroke-width="1.5"/>
        <circle cx="90" cy="90" r="42" fill="none" stroke="{LINE}" stroke-width="1" stroke-dasharray="3 4"/>
        {ring}
        <g data-or-array>
          <rect x="70" y="46" width="40" height="26" rx="3" fill="{BRAND}" opacity=".9"/>
          <path d="M70 72 L110 72 L114 78 L66 78 Z" fill="{BRAND2}" opacity=".55"/>
        </g>
        <g data-or-needle>
          <path d="M90 42 L98 90 L90 82 L82 90 Z" fill="{BRAND2}"/>
        </g>
        <circle cx="90" cy="90" r="5" fill="#fff" stroke="{BRAND2}" stroke-width="2"/>
      </svg>
      <div class="or-rose">{az}</div>
    </div>
    <div>
      <div class="or-field">
        <label>Panel tilt <b data-or-tiltval>23°</b></label>
        <input type="range" data-or-tilt min="0" max="45" step="1" value="23" aria-label="Panel tilt in degrees">
      </div>
      <div class="or-field">
        <label>Shading through the day</label>
        <div class="or-shades">{sh}</div>
      </div>
      <div class="or-out">
        <div class="k">Relative annual yield</div>
        <div class="v" data-or-pct>100%</div>
        <div class="or-track"><i data-or-bar style="width:100%"></i></div>
        <p data-or-note></p>
      </div>
    </div>
  </div>
  <p class="wx-note">Indicative planning figures for roughly 23°N, relative to a south-facing array at
  the local optimum tilt. Real numbers come out of a site survey — shading in particular behaves very
  differently depending on what is casting it and when.</p>
</div>'''


def daynight():
    return f'''<div class="wx daynight" data-daynight data-mode="day">
  <div class="wx-head"><b>Where the power comes from, either side of sunset</b><span>day / night</span></div>
  <div class="dn-toggle">
    <button type="button" data-dn="day">Daytime</button>
    <button type="button" data-dn="night">After dark</button>
  </div>
  <svg viewBox="0 0 720 260" role="img" aria-label="Energy flowing from panels to the home and battery by day, and from the battery to the home at night">
    <defs>
      <linearGradient id="dnFlow" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="{BRAND}" stop-opacity="0"/><stop offset="50%" stop-color="#dff4ff"/>
        <stop offset="100%" stop-color="{BRAND}" stop-opacity="0"/></linearGradient>
      <radialGradient id="dnSun"><stop offset="0%" stop-color="#fff"/><stop offset="45%" stop-color="{LIGHT}"/>
        <stop offset="100%" stop-color="{BRAND}"/></radialGradient>
      <filter id="dnGlow" x="-60%" y="-60%" width="220%" height="220%">
        <feGaussianBlur stdDeviation="2.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>

    <g class="dn-sky dn-sky-day">
      <circle cx="96" cy="52" r="40" fill="{BRAND}" opacity=".14"/>
      <circle cx="96" cy="52" r="17" fill="url(#dnSun)"/>
    </g>
    <g class="dn-sky dn-sky-night">
      <circle cx="96" cy="52" r="34" fill="{BRAND}" opacity=".1"/>
      <path d="M104 36a17 17 0 1 0 13 25 19 19 0 0 1-13-25z" fill="{LIGHT}" opacity=".8"/>
      <g fill="#cdefff" opacity=".8"><circle cx="150" cy="34" r="1.8"/><circle cx="176" cy="58" r="1.4"/>
        <circle cx="132" cy="72" r="1.5"/></g>
    </g>

    <g transform="translate(150,120) skewX(-16)">
      <rect x="0" y="0" width="118" height="60" rx="4" fill="#14456d" stroke="#2a86c9" stroke-width="1.2"/>
      <g stroke="#4aa5da" stroke-width=".9" opacity=".55"><path d="M29.5 0v60M59 0v60M88.5 0v60M0 20h118M0 40h118"/></g>
    </g>
    <text x="196" y="212" font-family="IBM Plex Mono,monospace" font-size="10" fill="{FAINT}" text-anchor="middle">ARRAY</text>

    <g transform="translate(330,128)">
      <rect x="0" y="0" width="70" height="56" rx="8" fill="#0b2f4d" stroke="{BRAND}" stroke-width="1.6"/>
      <rect x="28" y="-6" width="14" height="6" rx="2" fill="{BRAND}"/>
      <g fill="{BRAND}"><rect x="10" y="12" width="50" height="8" rx="2" opacity=".95"/>
        <rect x="10" y="24" width="50" height="8" rx="2" opacity=".7"/>
        <rect x="10" y="36" width="50" height="8" rx="2" opacity=".4"/></g>
    </g>
    <text x="365" y="212" font-family="IBM Plex Mono,monospace" font-size="10" fill="{FAINT}" text-anchor="middle">BATTERY</text>

    <g transform="translate(520,110)">
      <path d="M0 74V34L44 4l44 30v40z" fill="#0f3c60" stroke="#2a86c9" stroke-width="1.4"/>
      <rect x="32" y="48" width="24" height="26" rx="2" fill="{BRAND}" opacity=".5"/>
    </g>
    <text x="564" y="212" font-family="IBM Plex Mono,monospace" font-size="10" fill="{FAINT}" text-anchor="middle">YOUR HOME</text>

    <!-- day: array -> home, array -> battery -->
    <g class="dn-day">
      <path d="M270 150 H520" stroke="{BRAND}" stroke-width="1.6" opacity=".25" fill="none"/>
      <path d="M270 150 H520" stroke="url(#dnFlow)" stroke-width="3" fill="none" stroke-linecap="round"
            stroke-dasharray="20 230" filter="url(#dnGlow)">
        <animate attributeName="stroke-dashoffset" from="250" to="0" dur="2.4s" repeatCount="indefinite"/></path>
      <path d="M258 178 Q300 200 330 172" stroke="{BRAND}" stroke-width="1.6" opacity=".25" fill="none"/>
      <path d="M258 178 Q300 200 330 172" stroke="url(#dnFlow)" stroke-width="3" fill="none" stroke-linecap="round"
            stroke-dasharray="16 120" filter="url(#dnGlow)">
        <animate attributeName="stroke-dashoffset" from="136" to="0" dur="2.4s" repeatCount="indefinite"/></path>
    </g>
    <!-- night: battery -> home -->
    <g class="dn-night">
      <path d="M400 156 H520" stroke="{BRAND}" stroke-width="1.6" opacity=".25" fill="none"/>
      <path d="M400 156 H520" stroke="url(#dnFlow)" stroke-width="3" fill="none" stroke-linecap="round"
            stroke-dasharray="18 110" filter="url(#dnGlow)">
        <animate attributeName="stroke-dashoffset" from="128" to="0" dur="2s" repeatCount="indefinite"/></path>
    </g>
  </svg>
  <p class="dn-cap dn-cap-day">The array runs the house first. Whatever is left over charges the battery —
  which is why a system sized only on your daily total can still fall short if most of your use is after dark.</p>
  <p class="dn-cap dn-cap-night">Generation is zero. Everything the house draws now comes out of the battery,
  and it has to last until the sun comes back.</p>
</div>'''


def beforeafter():
    cam = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none">'
           '<path d="M3 8.5A2.5 2.5 0 0 1 5.5 6h1.7a2 2 0 0 0 1.7-.9l.7-1.1a2 2 0 0 1 1.7-.9h2.4a2 2 0 0 1 1.7.9'
           'l.7 1.1a2 2 0 0 0 1.7.9h1.7A2.5 2.5 0 0 1 21 8.5v9A2.5 2.5 0 0 1 18.5 20h-13A2.5 2.5 0 0 1 3 17.5z" '
           'stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>'
           '<circle cx="12" cy="13" r="3.6" stroke="currentColor" stroke-width="1.7"/></svg>')
    def pane(cls, title, desc, fn):
        return (f'<div class="ba-pane {cls}"><div class="photo-in"><div class="pi">{cam}</div>'
                f'<b>{title}</b><span>{desc}</span><code>{fn}</code></div></div>')
    return f'''<div class="wx ba" data-ba>
  <div class="wx-head"><b>The same roof, before and after</b><span>drag to compare</span></div>
  <div class="ba-frame">
    <div class="ba-bottom">{pane("b","Photo: after installation",
        "The finished array from the same position and lens as the before shot — that is what makes the comparison work.",
        "assets/ba-after.jpg")}</div>
    <div class="ba-top">{pane("a","Photo: bare rooftop, before",
        "The empty roof, shot from a fixed position. Take this one before the crew arrives.",
        "assets/ba-before.jpg")}</div>
    <div class="ba-grip"></div>
    <span class="ba-tag l">BEFORE</span><span class="ba-tag r">AFTER</span>
  </div>
  <p class="wx-note">Both frames need the same camera position, height and focal length, or the slider reads
  as two different roofs.</p>
</div>'''


def journey(steps):
    links = "".join(f'<a href="#{sid}"><i></i>{label}</a>' for sid, label in steps)
    return f'<nav class="journey" data-journey aria-label="Page sections">{links}</nav>'


def monthchart():
    # relative seasonal shape, normalised to the best month
    months = [("Jan",.88),("Feb",.95),("Mar",1.00),("Apr",.99),("May",.96),("Jun",.78),
              ("Jul",.58),("Aug",.60),("Sep",.79),("Oct",.92),("Nov",.88),("Dec",.85)]
    W, H, BASE, TOP, X0 = 720, 300, 232, 56, 56
    bw, gap = 44, 12
    out = []
    for i in range(0, 5):
        yv = BASE - (BASE - TOP) * i / 4
        out.append(f'<line x1="{X0}" y1="{yv:.0f}" x2="{W-40}" y2="{yv:.0f}" stroke="{LINE}" stroke-width="1"/>')
        out.append(f'<text x="{X0-10}" y="{yv+4:.0f}" font-family="IBM Plex Mono,monospace" font-size="10" '
                   f'font-weight="700" fill="{FAINT}" text-anchor="end">{i*25}%</text>')
    for i, (m, v) in enumerate(months):
        x = X0 + 12 + i * (bw + gap)
        h = (BASE - TOP) * v
        low = v < .7
        out.append(f'<rect class="ig-bar-v" x="{x}" y="{BASE-h:.1f}" width="{bw}" height="{h:.1f}" rx="6" '
                   f'fill="{"url(#mcLow)" if low else "url(#mcHi)"}" style="transition-delay:{i*55}ms"/>')
        out.append(f'<text x="{x+bw/2}" y="{BASE-h-10:.0f}" font-family="IBM Plex Mono,monospace" font-size="11" '
                   f'font-weight="700" fill="{BRAND2 if not low else SOFT}" text-anchor="middle">{int(v*100)}</text>')
        out.append(f'<text x="{x+bw/2}" y="{BASE+22}" font-family="Plus Jakarta Sans,sans-serif" font-size="11.5" '
                   f'font-weight="700" fill="{SOFT}" text-anchor="middle">{m}</text>')
    out.append(f'<rect x="{X0+12+6*(bw+gap)-6}" y="{TOP-14}" width="{2*(bw+gap)}" height="{BASE-TOP+30}" rx="10" '
               f'fill="none" stroke="{BRAND}" stroke-width="1.4" stroke-dasharray="5 4" opacity=".6"/>')
    out.append(f'<text x="{X0+12+6*(bw+gap)+bw}" y="{TOP-22}" font-family="IBM Plex Mono,monospace" font-size="10.5" '
               f'font-weight="700" fill="{BRAND2}" text-anchor="middle">MONSOON</text>')
    return f'''<div class="wx" >
  <div class="wx-head"><b>Generation isn't flat across the year</b><span>relative shape</span></div>
  <svg class="info monthchart" viewBox="0 0 {W} {H}" role="img" aria-label="Bar chart of relative monthly solar generation across a year, dipping through the monsoon">
    <defs>
      <linearGradient id="mcHi" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0%" stop-color="{BRAND2}"/><stop offset="100%" stop-color="{LIGHT}"/></linearGradient>
      <linearGradient id="mcLow" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0%" stop-color="#7fa8c4"/><stop offset="100%" stop-color="#b9d5e6"/></linearGradient>
    </defs>
    {"".join(out)}
  </svg>
  <p class="wx-note">Indicative seasonal shape for Gujarat, indexed to the best month — not kWh. The point is
  the monsoon dip: a system sized on a summer month alone will disappoint in July. Annual totals are what matter.</p>
</div>'''
