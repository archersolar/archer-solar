#!/usr/bin/env python3
"""Revert the colour pass: back to the white / paper / navy rhythm and the
single-blue card treatment.

Undoes src/colorize.py and the tile blocks from src/add_media.py. Photo slots
are kept (they were asked for separately) but restyled by css/pages.css.
"""
import re, pathlib

SRC = pathlib.Path(__file__).parent / "pages"
TEMPLATE = pathlib.Path(__file__).parent / "city-template.html"

WASH = re.compile(r"\s*\bsec-(?:white|sky|lilac|aqua|cream|mist)\b")
ACCENT = re.compile(r"\s*\bac-[1-5]\b")
EYEBROW = re.compile(r'(class="eyebrow)\s+e[1-5]"')
sec_open = re.compile(r"<section\b([^>]*)>")
cls_attr = re.compile(r'class="([^"]*)"')

# the whole "At a Glance" tile section that add_media.py injected
TILE_SECTION = re.compile(
    r"\n<!-- =+ AT A GLANCE =+ -->\s*<section[^>]*id=\"at-a-glance\".*?</section>\n",
    re.S)


def restore_sections(html):
    """Alternate plain (paper) and white again, skipping the dark sections."""
    i = {"n": 0}

    def repl(m):
        attrs = m.group(1)
        cm = cls_attr.search(attrs)
        classes = cm.group(1).split() if cm else []
        if "section" not in classes:
            return m.group(0)
        if "on-dark" in classes:
            return WASH.sub("", m.group(0))
        attrs = WASH.sub("", attrs)
        attrs = re.sub(r'\s*style="background:\s*#fff;?"', "", attrs)
        if i["n"] % 2 == 1:
            attrs = attrs.rstrip() + ' style="background:#fff;"'
        i["n"] += 1
        return f"<section{attrs}>"

    return sec_open.sub(repl, html)


def run(paths):
    for p in paths:
        s = orig = p.read_text(encoding="utf-8")
        s = TILE_SECTION.sub("\n", s)
        s = restore_sections(s)
        s = ACCENT.sub("", s)
        s = EYEBROW.sub(r'\1"', s)
        s = re.sub(r'(class="pills)\s+varied"', r'\1"', s)
        s = re.sub(r'(class="callout)\s+c[2-4]"', r'\1"', s)
        if s != orig:
            p.write_text(s, encoding="utf-8")
            print(f"  reverted {p.name}")


if __name__ == "__main__":
    targets = [p for p in sorted(SRC.glob("*.html")) if p.stem != "index"]
    targets.append(TEMPLATE)
    run(targets)
