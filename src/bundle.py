#!/usr/bin/env python3
"""Bundle one built page into a single self-contained HTML file.

Artifacts are one page with no external requests, so every stylesheet, script
and image has to be inlined. Google Fonts is the one allowed remote host.
"""
import base64, mimetypes, pathlib, re, sys

ROOT = pathlib.Path(__file__).parent.parent


def data_uri(path: pathlib.Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def inline_css_assets(css: str) -> str:
    """url('../assets/x.jpg') inside a stylesheet -> data URI."""
    def repl(m):
        raw = m.group(2).strip()
        p = (ROOT / raw.replace("../", "")).resolve()
        return f"url({m.group(1)}{data_uri(p)}{m.group(3)})" if p.exists() else m.group(0)
    return re.sub(r"url\((['\"]?)((?:\.\./)?assets/[^)'\"]+)(['\"]?)\)", repl, css)


def bundle(slug: str, out_name: str) -> pathlib.Path:
    html = (ROOT / f"{slug}.html").read_text(encoding="utf-8")

    # 1 · stylesheets -> inline <style>
    def css_repl(m):
        href = m.group(1)
        if href.startswith("http"):
            return m.group(0)                      # Google Fonts stays remote
        p = ROOT / href
        return f"<style>\n{inline_css_assets(p.read_text(encoding='utf-8'))}\n</style>" if p.exists() else ""
    html = re.sub(r'<link rel="stylesheet" href="([^"]+)"\s*/?>', css_repl, html)

    # 2 · scripts -> inline
    def js_repl(m):
        p = ROOT / m.group(1)
        return f"<script>\n{p.read_text(encoding='utf-8')}\n</script>" if p.exists() else ""
    html = re.sub(r'<script src="([^"]+)"></script>', js_repl, html)

    # 3 · <img src>, favicon and inline background-image -> data URIs
    def img_repl(m):
        p = ROOT / m.group(2)
        return f'{m.group(1)}"{data_uri(p)}"' if p.exists() else m.group(0)
    html = re.sub(r'(src=|href=)"(assets/[^"]+)"', img_repl, html)

    def bg_repl(m):
        p = ROOT / m.group(2)
        return f"url({m.group(1)}{data_uri(p)}{m.group(3)})" if p.exists() else m.group(0)
    html = re.sub(r"url\((['\"]?)(assets/[^)'\"]+)(['\"]?)\)", bg_repl, html)

    # 4 · links to pages that aren't in this bundle would 404 inside an artifact
    html = re.sub(r'href="(?!http|#|tel:|mailto:)([a-z0-9-]+)\.html((?:#[a-z-]+)?)"',
                  lambda m: f'href="#" data-offsite="{m.group(1)}.html"', html)

    # 5 · strip the artifact's own doc scaffolding — it gets wrapped at publish
    html = re.sub(r"</?(?:!doctype html|html[^>]*|head|body[^>]*)>", "", html, flags=re.I)

    note = '''
<div id="bundleNote" style="position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:500;
  background:rgba(10,31,46,.92);color:#fff;font:600 13px/1.5 'Plus Jakarta Sans',sans-serif;
  padding:11px 18px;border-radius:99px;box-shadow:0 12px 34px -12px rgba(0,0,0,.6);
  display:flex;align-items:center;gap:12px;backdrop-filter:blur(8px);">
  <span>Single-page preview — links to other pages are inert here</span>
  <button onclick="this.parentNode.remove()" aria-label="Dismiss"
    style="background:rgba(255,255,255,.16);border:none;color:#fff;width:22px;height:22px;
    border-radius:50%;cursor:pointer;font:700 13px/1 sans-serif;">×</button>
</div>
<script>
document.querySelectorAll("[data-offsite]").forEach(function(a){
  a.addEventListener("click", function(e){ e.preventDefault(); });
  a.style.cursor = "default";
});
</script>'''
    html += note
    out = ROOT / out_name
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    slug = sys.argv[1] if len(sys.argv) > 1 else "homes"
    name = sys.argv[2] if len(sys.argv) > 2 else "_bundle.html"
    p = bundle(slug, name)
    print(f"  {slug} -> {p.name}  {p.stat().st_size/1024/1024:.2f} MB")
