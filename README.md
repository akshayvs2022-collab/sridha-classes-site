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

## 3. Private access from your laptop and phone

This project is intended for **personal/private use**. Keep the GitHub repository private. Do not enable
GitHub Pages or publish this folder to a public static host.

### One-time setup

1. Install Tailscale on your Windows laptop: https://tailscale.com/download/windows
2. Sign in and connect the laptop to your personal Tailscale network (tailnet).
3. Install the Tailscale app on your Android/iPhone: https://tailscale.com/download
4. Sign in on the phone using the **same account** as the laptop.
5. Confirm both devices appear in your Tailscale admin console: https://login.tailscale.com/admin/machines

### Start the website on Windows 11

1. Open this project folder in File Explorer.
2. Right-click `start-private.ps1` and choose **Run with PowerShell**. If Windows blocks the script,
   open PowerShell in this folder and run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\start-private.ps1
   ```
3. The script checks that Tailscale is connected, detects this laptop's Tailscale IP, and starts the
   website on port 8000 bound **only to that Tailscale IP**.
4. Open the printed `http://100.x.x.x:8000` address in the laptop browser and in the phone browser.
   Keep the PowerShell window and laptop switched on while using the site. Press Ctrl+C to stop it.

### Important privacy and availability notes

- The phone must have Tailscale connected and use the same tailnet. Do not share the Tailscale network
  with people who should not access this site.
- The laptop must be awake, connected to the internet, and running the server script. This is not
  cloud hosting and will not work while the laptop is shut down.
- The script binds to the laptop's Tailscale IP, not its public IP. Do not configure router port
  forwarding for this website.
- `robots.txt` asks compliant crawlers not to crawl this private-use site. This is only a crawler
  directive, **not access control**; Tailscale network access is the privacy boundary. Never expose
  this site on a public host or rely on `robots.txt` to protect private pages.
- This static website has no login system or backend; private access is provided by the Tailscale
  network boundary. The enquiry form only opens WhatsApp and does not store submissions.
- If the server is stopped, start the script again. The Tailscale IP can be checked in the Tailscale app.

---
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
- **`sitemap.xml`** — retained as a deployment placeholder only; it is not advertised by `robots.txt` while this site is private. Do not treat either file as an access-control mechanism.

---

## 6. Accessibility & quality notes

- Semantic landmarks (`header`, `nav`, `main`, `footer`, `article`), skip-link, `aria-current="page"`.
- Hamburger button uses `aria-expanded` / `aria-controls`; closes on Escape, link click and resize.
- Visible `:focus-visible` outlines on all interactive elements.
- Body text contrast ≥ 4.5:1 (deep green `#0f5132` on `#fdfbf7`, ink `#1b1a17` on white).
- Devanagari line-height 1.75 (prose 1.85) for readability.
- Responsive from 360 px up; wide tables scroll inside `.table-wrap` instead of the page.
- `prefers-reduced-motion` respected; a print stylesheet strips navigation and chrome.
