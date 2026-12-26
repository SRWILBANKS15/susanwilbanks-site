# susanwilbanks.com

Static Author & Educator Hub for **Susan Wilbanks, PhD** — featuring textbook companion resources, searchable glossaries, quick-reference guides, faculty adoption forms, and interactive teaching/study web apps.

## Local Build & Preview

```bash
python3 build.py
python3 -m http.server 8000 --directory dist
```

Then open `http://localhost:8000` in your browser.

## Syncing Updated Textbooks from `wilbanks-teaching-os`

Run this one-command export from `wilbanks-teaching-os` whenever you update chapters, glossaries, covers, or quick-reference guides:

```bash
cd /Users/swilbank/wilbanks-teaching-os
./.venv/bin/python scripts/export_public_site_data.py --out-dir /Users/swilbank/susanwilbanks-site
cd /Users/swilbank/susanwilbanks-site
python3 build.py
```

> **Safety guarantee:** The export script never reads or copies Instructor Guides, Answer Keys, exams, or student files.

## Enabling Instant Native Forms (Optional, Free)

Forms work immediately out of the box via a pre-filled `mailto:` fallback. To have Instructor Guide requests, errata reports, and contact forms submit directly in the background without opening the visitor's email app:

1. Create a free account at [Formspree](https://formspree.io) or [Web3Forms](https://web3forms.com).
2. Paste your form endpoint URL into `data/site.json` under `"form_endpoint"`.
3. Rebuild and push to GitHub.

## Deploying to GitHub Pages with `susanwilbanks.com`

1. Create a new **public** GitHub repository named `susanwilbanks-site`.
2. Push this folder to GitHub:
   ```bash
   git init
   git branch -M main
   git add .
   git commit -m "Initial build of susanwilbanks.com"
   git remote add origin https://github.com/<YOUR-GITHUB-USERNAME>/susanwilbanks-site.git
   git push -u origin main
   ```
3. In GitHub → **Settings → Pages**:
   - Under **Build and deployment → Source**, choose **GitHub Actions**.
   - Under **Custom domain**, enter `susanwilbanks.com` and click **Save** (check **Enforce HTTPS** once DNS propagates).
4. At your domain registrar (where you manage `susanwilbanks.com` DNS), replace the old Google Sites records with GitHub Pages DNS records:
   - **A records** for `@` (`susanwilbanks.com`):
     - `185.199.108.153`
     - `185.199.109.153`
     - `185.199.110.153`
     - `185.199.111.153`
   - **CNAME record** for `www`:
     - `<YOUR-GITHUB-USERNAME>.github.io`
