# SRIDHA CLASSES — static website

Static, framework-free website for **SRIDHA CLASSES / श्रीधा क्लासेस** (Uttarakhand) — coaching for
UKPSC (PCS Prelims) and UKSSSC (Group C, Patwari, Forest Guard).

Plain HTML + one CSS file + one JS file. No build step, no npm, no framework.

---

## 1. What is in this folder

```
sridha-classes-site/
├── index.html                                            होम
├── current-affairs.html                                  करेंट अफेयर्स archive (search + exam filter)
├── current-affairs/
│   └── weekly-current-affairs-2026-12-07.html            full weekly digest
├── ukpsc-notes.html                                      UKPSC नोट्स
├── ukpsc-pyq.html                                        UKPSC PYQ
├── uksssc-notes.html                                     UKSSSC नोट्स
├── uksssc-pyq.html                                       UKSSSC PYQ
├── contact.html                                          संपर्क + WhatsApp enquiry form
├── 404.html                                              custom "page not found"
├── assets/
│   ├── styles.css                                        all styling (deep green #0f5132 + saffron #e8871e)
│   └── app.js                                            menu, filters, search, WhatsApp form
├── robots.txt
├── sitemap.xml
├── .nojekyll                                             tells GitHub Pages to serve files as-is
└── README.md
```

All internal links are **relative** (`ukpsc-notes.html`, `../assets/styles.css`) so the site works both at
`https://username.github.io/repo-name/` and on a custom domain. There are **no leading-slash links**.

---

## 2. Preview locally

Just double-click `index.html`, or run a tiny server (recommended, so relative paths behave exactly as deployed):

```bash
cd sridha-classes-site
python3 -m http.server 8000
# open http://localhost:8000
```

---

## 3. Deploy to GitHub Pages (exact steps)

1. **Create the repository** — github.com → **New repository** → name it `sridha-classes-site`
   (or `<your-username>.github.io` if you want the site at the root domain) → Public → **Create**.
2. **Upload the files** — on the repo page click **Add file → Upload files**, drag in *everything inside*
   `sridha-classes-site/` (the `index.html`, all `.html` pages, `assets/`, `404.html`, `robots.txt`,
   `sitemap.xml`, `.nojekyll`, `README.md`), then **Commit changes**.
   *Alternatively, with git:*
   ```bash
   cd sridha-classes-site
   git init
   git add .
   git commit -m "SRIDHA CLASSES website"
   git branch -M main
   git remote add origin https://github.com/<username>/sridha-classes-site.git
   git push -u origin main
   ```
   > The `.nojekyll` file must be uploaded too. It stops GitHub from running Jekyll and keeps every
   > file (including folders starting with `_`) served exactly as-is. If your file manager hides it,
   > it is still in the ZIP — use `git add .` or enable "show hidden files".
3. **Turn on Pages** — repo → **Settings → Pages** → *Build and deployment* → **Source: Deploy from a
   branch** → **Branch: `main`**, folder **`/ (root)`** → **Save**.
4. **Wait ~1 minute**, then open `https://<username>.github.io/sridha-classes-site/`.
   Every page is reachable from the menu; `404.html` is picked up automatically by GitHub Pages.
5. **Custom domain (optional)** — Settings → Pages → **Custom domain**, enter e.g.
   `www.sridhaclasses.in` → **Save**. GitHub creates a `CNAME` file in the repo — keep it.
   At your domain registrar add:
   - `CNAME` record: `www` → `<username>.github.io`
   - For the apex domain (`sridhaclasses.in`): four `A` records → `185.199.108.153`,
     `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   Then tick **Enforce HTTPS** (the certificate is issued automatically, usually within an hour).

### After deploying

- **Update `sitemap.xml` and `robots.txt`** — both contain the placeholder host
  `https://sridhaclasses.github.io/sridha-classes-site/`. Replace it with your real URL.
- Test the site on a phone at 360 px width; the layout is mobile-first with a hamburger menu.

---

## 4. Editing content

| To change… | Edit… |
|---|---|
| Phone number / WhatsApp links | Search for `917454840610` in all `.html` files (and `assets/app.js`, line with `wa.me`). The visible number is `+91 74548 40610`. |
| Colours, spacing, fonts | `assets/styles.css` — CSS variables at the top (`--green`, `--saffron`, `--paper`, …) |
| Menu items | The `<nav class="site-nav">` block in each page (identical on every page) |
| Adding a new weekly digest | Copy `current-affairs/weekly-current-affairs-2026-12-07.html`, replace the `<article class="prose">` content, then add a matching `<li data-ca-item data-exam="ukpsc uksssc" data-search="…">` entry in `current-affairs.html` |
| Enquiry form fields | `contact.html` form + the message template in `assets/app.js` (`enquiry form → WhatsApp`) |

The enquiry form has **no backend**: on submit it builds a `wa.me` link with the visitor's name,
chosen exam and question pre-filled, and opens WhatsApp. Nothing is stored.

---

## 5. Content status / placeholders

Deliberately **not invented** (the brief forbids it) — these remain placeholders or generic:

- **Fees, batch dates/timings, faculty names, toppers, results, student counts** — not present anywhere.
  The contact page says the details are shared on WhatsApp.
- **Full address** — contact page shows only "उत्तराखंड" (state-level) and says the detailed address is
  shared on WhatsApp.
- **Notes and PYQ pages** — real page structure, intro and syllabus/subject grids, but the actual notes
  and question papers are marked **"सामग्री जोड़ी जा रही है — WhatsApp पर प्राप्त करें"**.
- **Current-affairs archive** — one real digest (30 Nov – 7 Dec 2026). The search box and UKPSC/UKSSSC
  filter work; more entries simply need to be appended.
- **Exam pattern text** — the given anchors only, each followed by
  "नवीनतम पैटर्न आधिकारिक वेबसाइट पर जाँचें".
- **`sitemap.xml` / `robots.txt` host** — placeholder GitHub Pages URL, replace after deployment.

---

## 6. Accessibility & quality notes

- Semantic landmarks (`header`, `nav`, `main`, `footer`, `article`), skip-link, `aria-current="page"`.
- Hamburger button uses `aria-expanded` / `aria-controls`; closes on Escape, link click and resize.
- Visible `:focus-visible` outlines on all interactive elements.
- Body text contrast ≥ 4.5:1 (deep green `#0f5132` on `#fdfbf7`, ink `#1b1a17` on white).
- Devanagari line-height 1.75 (prose 1.85) for readability.
- Responsive from 360 px up; wide tables scroll inside `.table-wrap` instead of the page.
- `prefers-reduced-motion` respected; a print stylesheet strips navigation and chrome.
