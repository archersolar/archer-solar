# Archer Solar — website

Static site. 26 pages built from `src/` by `build.py`. No server, no database.

## Making a change

1. Edit the **source**, not the built file:
   - a page  → `src/pages/<name>.html`
   - header/footer (every page) → `src/partial-header.html` / `src/partial-footer.html`
   - a city page → `src/city-template.html` + `src/cities.json`
   - styling → `css/*.css`
   - behaviour → `js/*.js`
2. Run `./publish.sh "what you changed"`
3. Live in ~30 seconds.

Editing `homes.html` in the root directly will work until the next build,
then get overwritten. Always edit `src/pages/homes.html`.

## Layout

    src/pages/*.html    page sources (front-matter + <main> content)
    src/partial-*.html  header and footer, shared by every page
    build.py            assembles sources + partials -> *.html in the root
    css/ js/ assets/    served as-is
    sitemap.xml         regenerate if you add or remove pages

## Things that are wired up

- **Lead forms** post to Web3Forms and arrive at archerrenewable@gmail.com.
  Key lives in `js/site.js` (`LEAD_ACCESS_KEY`). A failed send shows an error —
  it never shows a false success.
- **Canonical URLs** are `https://archersolar.in` (set in `build.py`, `SITE_URL`).
- **Photo placeholders**: drop a file at the path shown in the dashed box and it
  appears on the next build. Still empty: `referral-handover.jpg`, `city-*.jpg`.

## Source images

Originals live in `../archer-solar-source-images/` — deliberately outside this
repo (282 MB). Only web-sized derivatives belong in `assets/`.
