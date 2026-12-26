#!/usr/bin/env python3
"""
Zero-dependency Python static site generator for susanwilbanks.com.
Reads `data/site.json` and `data/books.json` and outputs a complete
GitHub Pages / Cloudflare Pages ready site in `dist/`.
"""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ASSETS_DIR = ROOT / "assets"
DIST_DIR = ROOT / "dist"


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def render_inline_md(text: str) -> str:
    """Convert basic markdown bold/italic/code safely to HTML while preserving $...$ math."""
    s = esc(text)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


def ensure_fallback_cover(book: dict[str, Any]) -> str:
    """Return relative cover path, generating a polished editorial SVG cover if none exists."""
    if book.get("cover_image"):
        return book["cover_image"]

    slug = book["slug"]
    pal = book["palette"]
    svg_rel = f"assets/covers/{slug}.svg"
    svg_path = ROOT / svg_rel
    svg_path.parent.mkdir(parents=True, exist_ok=True)

    title_words = book["title"].split()
    line1 = " ".join(title_words[:2]) if len(title_words) > 2 else book["title"]
    line2 = " ".join(title_words[2:]) if len(title_words) > 2 else ""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 350 500" role="img" aria-label="{esc(book['title'])} cover">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{pal['primary']}"/>
      <stop offset="100%" stop-color="{pal['deep']}"/>
    </linearGradient>
  </defs>
  <rect width="350" height="500" fill="url(#bg)"/>
  <rect x="0" y="0" width="14" height="500" fill="rgba(0,0,0,0.22)"/>
  <rect x="34" y="42" width="56" height="5" rx="2" fill="{pal['accent']}"/>
  <text x="34" y="76" fill="{pal['soft']}" font-family="Inter, sans-serif" font-size="11" font-weight="600" letter-spacing="2.2">{esc(book['edition'].upper())}</text>
  <text x="34" y="148" fill="#FFFFFF" font-family="Georgia, serif" font-size="31" font-weight="700">{esc(line1)}</text>
  <text x="34" y="186" fill="#FFFFFF" font-family="Georgia, serif" font-size="31" font-weight="700">{esc(line2)}</text>
  <text x="34" y="230" fill="rgba(255,255,255,0.82)" font-family="Inter, sans-serif" font-size="13">{esc(book.get('subtitle', '')[:44])}</text>
  <circle cx="290" cy="360" r="78" fill="{pal['accent']}" fill-opacity="0.18"/>
  <circle cx="265" cy="390" r="46" fill="{pal['soft']}" fill-opacity="0.22"/>
  <line x1="34" y1="422" x2="316" y2="422" stroke="rgba(255,255,255,0.24)" stroke-width="1"/>
  <text x="34" y="454" fill="#FFFFFF" font-family="Georgia, serif" font-size="16" font-weight="600">{esc(book['author'])}</text>
  <text x="34" y="476" fill="rgba(255,255,255,0.7)" font-family="Inter, sans-serif" font-size="11">susanwilbanks.com</text>
</svg>
"""
    svg_path.write_text(svg, encoding="utf-8")
    return svg_rel


def render_layout(
    *,
    site: dict[str, Any],
    title: str,
    description: str,
    active_nav: str,
    root_prefix: str,
    body_html: str,
    extra_head: str = "",
    extra_scripts: str = "",
    body_style: str = "",
) -> str:
    nav_items = [
        ("home", "Home", root_prefix or "./"),
        ("textbooks", "Textbooks", f"{root_prefix}textbooks/"),
        ("apps", "Web Apps", f"{root_prefix}apps/"),
        ("about", "About & Contact", f"{root_prefix}about/"),
    ]
    nav_links = "\n".join(
        f'<a href="{href}" class="{"active" if key == active_nav else ""}">{label}</a>'
        for key, label, href in nav_items
    )
    bmc_url = f"https://buymeacoffee.com/{site['buy_me_a_coffee_slug']}"
    style_attr = f' style="{esc(body_style)}"' if body_style else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{root_prefix}assets/css/style.css">
  {extra_head}
</head>
<body{style_attr}>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="site-brand" href="{root_prefix or './'}">
        <span class="site-brand-name">{esc(site['author']['name'])}</span>
        <span class="site-brand-sub">Textbooks &amp; Teaching Tools</span>
      </a>
      <button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" aria-label="Toggle navigation">Menu</button>
      <nav class="site-nav" data-site-nav aria-label="Main navigation">
        {nav_links}
      </nav>
    </div>
  </header>

  <main id="main-content">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>{esc(site['author']['name'])}</strong> &middot; {esc(site['author']['institution'])}
      </div>
      <div class="footer-links">
        <a href="{root_prefix}textbooks/">Textbooks</a>
        <a href="{root_prefix}apps/">Web Apps</a>
        <a href="{root_prefix}about/">About &amp; Contact</a>
        <a href="{esc(bmc_url)}" target="_blank" rel="noopener noreferrer">Support the Project</a>
      </div>
    </div>
  </footer>
  <script src="{root_prefix}assets/js/site.js"></script>
  {extra_scripts}
</body>
</html>
"""


def render_book_card(book: dict[str, Any], root_prefix: str) -> str:
    cover = ensure_fallback_cover(book)
    pal = book["palette"]
    style = f"--book-primary:{pal['primary']};--book-accent:{pal['accent']};--book-tint:{pal['tint']};"
    amazon_btn_label = book.get("amazon_label") or "Amazon"
    return f"""
    <article class="book-card" style="{style}">
      <div class="book-card-cover">
        <a href="{root_prefix}textbooks/{book['slug']}/">
          <img class="book-cover-img" src="{root_prefix}{esc(cover)}" alt="Cover of {esc(book['title'])}" loading="lazy">
        </a>
      </div>
      <div class="book-card-body">
        <div><span class="badge badge-live">{esc(book['status'])}</span></div>
        <h3 class="book-card-title">
          <a href="{root_prefix}textbooks/{book['slug']}/" style="text-decoration:none;color:inherit;">{esc(book['title'])}</a>
        </h3>
        <div class="book-card-meta">
          {book['chapter_count']} Chapters &middot; {book['part_count']} Parts &middot; {book['glossary_count']} Glossary Terms
        </div>
        <p>{esc(book['tagline'])}</p>
        <div class="book-card-actions">
          <a class="btn btn-primary btn-sm" href="{root_prefix}textbooks/{book['slug']}/">Companion Hub</a>
          <a class="btn btn-outline btn-sm" href="{esc(book['amazon_url'])}" target="_blank" rel="noopener noreferrer">{esc(amazon_btn_label)} &nearr;</a>
        </div>
      </div>
    </article>
    """


def render_app_card(app: dict[str, Any], root_prefix: str) -> str:
    tags_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in app.get("tags", []))
    extra_btn = ""
    if app.get("has_lms_guide"):
        extra_btn = f'<a class="btn btn-outline btn-sm" href="{root_prefix}apps/#lms-import-guide">LMS Import Guide</a>'
    elif app.get("related_book"):
        extra_btn = f'<a class="btn btn-outline btn-sm" href="{root_prefix}textbooks/{esc(app["related_book"])}/">Related Textbook</a>'

    return f"""
    <article class="app-card" data-app-category="{esc(app['category'])}" id="{esc(app['id'])}">
      <div class="app-card-top">
        <span class="badge badge-accent">{esc(app['audience'])}</span>
        <span class="badge">{esc(app['badge'])}</span>
      </div>
      <h3>{esc(app['name'])}</h3>
      <p>{esc(app['summary'])}</p>
      <p style="font-size:0.9rem;">{esc(app['details'])}</p>
      <div class="tag-row">{tags_html}</div>
      <div style="margin-top:auto;display:flex;flex-wrap:wrap;gap:0.6rem;">
        <a class="btn btn-primary btn-sm" href="{esc(app['url'])}" target="_blank" rel="noopener noreferrer">{esc(app['cta'])} &nearr;</a>
        {extra_btn}
      </div>
    </article>
    """


def build_home(site: dict[str, Any], books: list[dict[str, Any]]) -> str:
    total_chapters = sum(b["chapter_count"] for b in books)
    total_terms = sum(b["glossary_count"] for b in books)
    books_html = "\n".join(render_book_card(b, "") for b in books)
    apps_html = "\n".join(render_app_card(a, "") for a in site["web_apps"])
    bmc_url = f"https://buymeacoffee.com/{site['buy_me_a_coffee_slug']}"

    headshot = site["author"].get("headshot", "")
    avatar_html = (
        f'<img class="author-avatar" src="{esc(headshot)}" alt="{esc(site["author"]["name"])}">'
        if headshot
        else ""
    )

    body = f"""
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <span class="eyebrow">Author &amp; Educator Hub</span>
          <h1>Interactive curricula for health &amp; human performance, and rehabilitation science.</h1>
          <p class="hero-lead">{esc(site['author']['hero_summary'])}</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="textbooks/">Explore Textbooks</a>
            <a class="btn btn-outline" href="apps/">Browse Web Apps</a>
          </div>
        </div>
        <div class="hero-card">
          <div class="hero-author-row">
            {avatar_html}
            <div>
              <strong style="display:block;font-family:var(--font-serif);font-size:1.15rem;color:var(--ink-primary);">{esc(site['author']['name'])}</strong>
              <span style="font-size:0.84rem;color:var(--ink-muted);">{esc(site['author']['role'])} &middot; Samford University</span>
            </div>
          </div>
          <p style="font-size:0.94rem;">Every textbook includes a searchable glossary, structured table of contents, errata log, and verification-gated Instructor Guides &amp; Answer Keys.</p>
          <div class="hero-stats">
            <div>
              <div class="stat-num">{len(books)}</div>
              <div class="stat-label">Textbooks</div>
            </div>
            <div>
              <div class="stat-num">{total_chapters}</div>
              <div class="stat-label">Chapters</div>
            </div>
            <div>
              <div class="stat-num">{total_terms}</div>
              <div class="stat-label">Glossary Terms</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-header">
          <div>
            <span class="eyebrow">Textbooks &amp; Companion Hubs</span>
            <h2>Published Volumes</h2>
            <p>Open any textbook hub for the full Table of Contents, interactive student glossary, quick-reference guides, errata, and faculty adoption resources.</p>
          </div>
          <a class="btn btn-outline btn-sm" href="textbooks/">View All Textbooks</a>
        </div>
        <div class="books-grid">
          {books_html}
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        <div class="section-header">
          <div>
            <span class="eyebrow">Interactive Utilities</span>
            <h2>Web Apps for Faculty &amp; Students</h2>
            <p>Free browser-based tools designed to remove friction from exam building, active-recall studying, and clinical reasoning.</p>
          </div>
          <a class="btn btn-outline btn-sm" href="apps/">Open App Gallery</a>
        </div>
        <div class="apps-grid">
          {apps_html}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="support-banner">
          <div>
            <h3>Enjoying these teaching tools and open companion resources?</h3>
            <p>Support ongoing hosting and the development of new classroom utilities for students and educators.</p>
          </div>
          <a class="btn btn-accent" href="{esc(bmc_url)}" target="_blank" rel="noopener noreferrer">Buy Me a Coffee &nearr;</a>
        </div>
      </div>
    </section>
    """
    return render_layout(
        site=site,
        title=f"{site['site_title']} — Textbooks & Teaching Tools",
        description=site["site_tagline"],
        active_nav="home",
        root_prefix="",
        body_html=body,
    )


def build_textbooks_index(site: dict[str, Any], books: list[dict[str, Any]]) -> str:
    books_html = "\n".join(render_book_card(b, "../") for b in books)
    body = f"""
    <section class="hero" style="padding:3rem 0;">
      <div class="container">
        <span class="eyebrow">Textbooks</span>
        <h1>Textbooks &amp; Companion Resources</h1>
        <p class="hero-lead" style="margin-bottom:0;">Course-agnostic, evidence-based textbooks written for undergraduate and entry-level graduate programs in kinesiology, exercise science, and rehabilitation.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="books-grid">
          {books_html}
        </div>
      </div>
    </section>
    """
    return render_layout(
        site=site,
        title=f"Textbooks — {site['site_title']}",
        description="Textbooks and companion resources by Susan Wilbanks, PhD.",
        active_nav="textbooks",
        root_prefix="../",
        body_html=body,
    )


def build_book_detail(site: dict[str, Any], book: dict[str, Any]) -> str:
    cover = ensure_fallback_cover(book)
    pal = book["palette"]
    body_style = f"--book-primary:{pal['primary']};--book-accent:{pal['accent']};--book-tint:{pal['tint']};"
    endpoint = site.get("form_endpoint", "")
    email = site["email"]

    # Overview paragraphs & features
    paras_html = "".join(f"<p>{render_inline_md(p)}</p>" for p in book.get("back_paragraphs", []))
    features_html = ""
    if book.get("back_features"):
        items = "".join(f"<li style='margin-bottom:0.55rem;'>{f}</li>" for f in book["back_features"])
        features_html = f"<h3 style='margin-top:1.75rem;'>Key Highlights</h3><ul style='color:var(--ink-secondary);padding-left:1.25rem;'>{items}</ul>"

    # TOC parts
    toc_parts_html = ""
    for part in book.get("parts", []):
        ch_items = "".join(
            f'<li><span class="toc-ch-num">Ch. {c["num"]:02d}</span><span>{esc(c["title"])}</span></li>'
            for c in part["chapters"]
        )
        toc_parts_html += f"""
        <div class="toc-part">
          <div class="toc-part-head">
            <div class="toc-part-num">Part {esc(part['roman'])}</div>
            <h3 style="margin:0.2rem 0 0.25rem;">{esc(part['title'])}</h3>
            <p style="margin:0;font-size:0.9rem;">{esc(part['subtitle'])}</p>
          </div>
          <ul class="toc-chapters">{ch_items}</ul>
        </div>
        """

    # Quick-Reference tables
    quick_ref_html = ""
    extra_head = ""
    extra_scripts = ""
    if book.get("quick_reference"):
        qr = book["quick_reference"]
        extra_head = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">'
        extra_scripts = (
            '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>'
            '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" '
            'onload="renderMathInElement(document.body,{delimiters:[{left:\'$$\',right:\'$$\',display:true},{left:\'$\',right:\'$\',display:false}]});"></script>'
        )
        sec_blocks = ""
        for sec in qr["sections"]:
            ths = "".join(f"<th>{esc(h)}</th>" for h in sec["headers"])
            trs = ""
            for row in sec["rows"]:
                tds = "".join(f"<td>{render_inline_md(cell)}</td>" for cell in row)
                trs += f"<tr>{tds}</tr>"
            sec_blocks += f"""
            <h3 style="margin-top:1.5rem;">{esc(sec['heading'])}</h3>
            <div class="ref-table-wrap">
              <table class="ref-table">
                <thead><tr>{ths}</tr></thead>
                <tbody>{trs}</tbody>
              </table>
            </div>
            """
        quick_ref_html = f"""
        <div id="quick-ref" style="margin-bottom:3rem;">
          <span class="eyebrow">Quick Reference</span>
          <h2>{esc(qr['title'])}</h2>
          <p>{esc(qr['intro'])}</p>
          {sec_blocks}
        </div>
        """

    # PlayLab bots
    bots_html = ""
    if book.get("playlab_bots"):
        bot_cards = ""
        for bot in book["playlab_bots"]:
            bot_cards += f"""
            <div class="callout">
              <span class="badge badge-accent">Companion AI Study Bot</span>
              <h3 style="margin-top:0.65rem;">{esc(bot['name'])}</h3>
              <p>{esc(bot['description'])}</p>
              <a class="btn btn-primary btn-sm" href="{esc(bot['url'])}" target="_blank" rel="noopener noreferrer">Open on PlayLab.ai &nearr;</a>
            </div>
            """
        bots_html = f"<div style='margin-bottom:2.5rem;'>{bot_cards}</div>"

    # Interactive Glossary
    chapters_present = sorted({int(g["chapter"]) for g in book["glossary"]})
    ch_options = '<option value="ALL">All Chapters</option>' + "".join(
        f'<option value="{c}">Chapter {c}</option>' for c in chapters_present
    )
    letters = ["ALL"] + [chr(i) for i in range(ord("A"), ord("Z") + 1)] + ["#"]
    letter_btns = "".join(
        f'<button type="button" class="letter-btn {"active" if l == "ALL" else ""}" data-glossary-letter="{l}">{l}</button>'
        for l in letters
    )
    glossary_items_html = "".join(
        f"""
        <div class="glossary-item" data-glossary-item data-term="{esc(g['term'].lower())}" data-def="{esc(g['definition'].lower())}" data-ch="{g['chapter']}">
          <div class="glossary-term-row">
            <span class="glossary-term">{esc(g['term'])}</span>
            <span class="glossary-ch">Ch. {g['chapter']}</span>
          </div>
          <p class="glossary-def">{render_inline_md(g['definition'])}</p>
        </div>
        """
        for g in book["glossary"]
    )

    # Errata list
    errata_list_html = (
        "<p>No confirmed errata have been logged for this edition yet. If you spot a typo, discrepancy, or question about a cited study, please report it below.</p>"
        if not book.get("errata")
        else "<ul>" + "".join(f"<li>{esc(e)}</li>" for e in book["errata"]) + "</ul>"
    )

    subtitle_html = f'<p class="hero-lead" style="margin-bottom:0.75rem;">{esc(book["subtitle"])}</p>' if book.get("subtitle") else ""
    edition_note_html = (
        f'<div class="callout" style="margin:1rem 0 0;padding:0.9rem 1.15rem;font-size:0.92rem;">'
        f'<strong>Edition Note:</strong> {esc(book["edition_note"])}</div>'
        if book.get("edition_note")
        else ""
    )
    amazon_cta = book.get("amazon_label") or "Purchase on Amazon"

    body = f"""
    <section class="book-hero">
      <div class="container book-hero-grid">
        <img class="book-hero-cover" src="../../{esc(cover)}" alt="Cover of {esc(book['title'])}">
        <div>
          <span class="badge badge-live">{esc(book['status'])}</span>
          <span class="badge" style="margin-left:0.4rem;">{esc(book['edition'])} &middot; {esc(book['copyright_year'])}</span>
          <h1 style="margin-top:0.75rem;">{esc(book['title'])}</h1>
          {subtitle_html}
          <p>{esc(book['tagline'])}</p>
          <p style="font-size:0.9rem;"><strong>Intended Audience:</strong> {esc(book['audience'])}</p>
          {edition_note_html}
          <div class="hero-actions" style="margin-top:1.35rem;">
            <a class="btn btn-accent" href="{esc(book['amazon_url'])}" target="_blank" rel="noopener noreferrer">{esc(amazon_cta)} &nearr;</a>
            <a class="btn btn-primary" href="#student" onclick="document.querySelector('[data-tab-target=student]').click();">Student Companion</a>
            <a class="btn btn-outline" href="#faculty" onclick="document.querySelector('[data-tab-target=faculty]').click();">Request Instructor Guide</a>
          </div>
        </div>
      </div>
    </section>

    <div class="book-tabs" role="tablist" aria-label="Textbook sections">
      <div class="container book-tabs-inner">
        <button class="tab-btn active" type="button" role="tab" aria-selected="true" data-tab-target="overview">Overview &amp; Table of Contents</button>
        <button class="tab-btn" type="button" role="tab" aria-selected="false" data-tab-target="student">Student Companion ({book['glossary_count']} Terms)</button>
        <button class="tab-btn" type="button" role="tab" aria-selected="false" data-tab-target="faculty">For Adopting Faculty</button>
        <button class="tab-btn" type="button" role="tab" aria-selected="false" data-tab-target="errata">Errata &amp; Feedback</button>
      </div>
    </div>

    <div class="container">
      <section class="tab-panel active" data-tab-panel="overview">
        <div style="max-width:74ch;margin-bottom:2.5rem;">
          <h2>About This Textbook</h2>
          {paras_html}
          {features_html}
        </div>
        <h2>Table of Contents ({book['chapter_count']} Chapters)</h2>
        {toc_parts_html}
      </section>

      <section class="tab-panel" data-tab-panel="student">
        {bots_html}
        {quick_ref_html}
        <div id="glossary" data-glossary-root>
          <span class="eyebrow">Interactive Study Tool</span>
          <h2>Searchable Glossary ({book['glossary_count']} Key Terms)</h2>
          <p>Filter key terms by keyword, chapter, or starting letter.</p>
          <div class="glossary-controls">
            <input class="glossary-search" type="search" placeholder="Search terms or definitions..." aria-label="Search glossary" data-glossary-search>
            <select class="glossary-select" aria-label="Filter by chapter" data-glossary-chapter>
              {ch_options}
            </select>
            <span class="glossary-count" data-glossary-count>Showing {book['glossary_count']} of {book['glossary_count']} terms</span>
          </div>
          <div class="glossary-letters" role="group" aria-label="Filter by starting letter">
            {letter_btns}
          </div>
          <div class="glossary-list">
            {glossary_items_html}
          </div>
        </div>
      </section>

      <section class="tab-panel" data-tab-panel="faculty">
        <div class="callout">
          <span class="badge badge-live">Verified Faculty Resource</span>
          <h2 style="margin-top:0.65rem;">Instructor Guide &amp; Answer Key</h2>
          <p>{esc(book['instructor_guide_note'])}</p>
          <p style="margin-bottom:0;font-size:0.9rem;">To protect assessment integrity, Instructor Guides and Answer Keys are distributed directly to verified faculty using an institutional (<code>.edu</code>) email address.</p>
        </div>

        <div class="form-card">
          <h3>Request Instructor Guide / Adoption Inquiry</h3>
          <form data-smart-form data-endpoint="{esc(endpoint)}" data-fallback-email="{esc(email)}" data-subject="Instructor Guide Request: {esc(book['short_title'])}">
            <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
            <input type="hidden" name="Book" value="{esc(book['title'])}">
            <input type="hidden" name="Request Type" value="Faculty Adoption / Instructor Guide">
            <div class="form-row">
              <div class="form-group">
                <label for="fac-name">Full Name</label>
                <input id="fac-name" name="Name" type="text" required placeholder="Dr. Jane Smith">
              </div>
              <div class="form-group">
                <label for="fac-email">Institutional Email (.edu)</label>
                <input id="fac-email" name="Email" type="email" required placeholder="jsmith@university.edu">
              </div>
            </div>
            <div class="form-row">
              <div class="form-group">
                <label for="fac-inst">Institution &amp; Department</label>
                <input id="fac-inst" name="Institution" type="text" required placeholder="University — Dept. of Kinesiology">
              </div>
              <div class="form-group">
                <label for="fac-course">Course Name &amp; Est. Enrollment</label>
                <input id="fac-course" name="Course" type="text" placeholder="KINE 310 (~35 students)">
              </div>
            </div>
            <div class="form-group">
              <label for="fac-profile">Faculty Directory / Profile URL (for quick verification)</label>
              <input id="fac-profile" name="Faculty Profile URL" type="url" placeholder="https://...">
            </div>
            <div class="form-group">
              <label for="fac-notes">Notes or Adoption Questions</label>
              <textarea id="fac-notes" name="Notes" placeholder="Let me know if you are evaluating for an upcoming term or already adopting."></textarea>
            </div>
            <button class="btn btn-primary" type="submit">Submit Faculty Request</button>
            <div class="form-status" data-form-status aria-live="polite"></div>
          </form>
        </div>
      </section>

      <section class="tab-panel" data-tab-panel="errata">
        <div class="callout">
          <h2>Published Errata &amp; Clarifications</h2>
          {errata_list_html}
        </div>
        <div class="form-card">
          <h3>Report an Error or Suggest an Improvement</h3>
          <p style="font-size:0.92rem;">Readers who notice a typo, calculation discrepancy, or question about a cited study are warmly encouraged to report it here.</p>
          <form data-smart-form data-endpoint="{esc(endpoint)}" data-fallback-email="{esc(email)}" data-subject="Errata / Reader Feedback: {esc(book['short_title'])}">
            <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
            <input type="hidden" name="Book" value="{esc(book['title'])}">
            <input type="hidden" name="Request Type" value="Errata / Feedback">
            <div class="form-row">
              <div class="form-group">
                <label for="err-name">Your Name (optional)</label>
                <input id="err-name" name="Name" type="text" placeholder="Student or Faculty Name">
              </div>
              <div class="form-group">
                <label for="err-email">Email (optional, if you'd like a reply)</label>
                <input id="err-email" name="Email" type="email" placeholder="you@example.edu">
              </div>
            </div>
            <div class="form-group">
              <label for="err-loc">Chapter, Section, or Page Number</label>
              <input id="err-loc" name="Location" type="text" required placeholder="e.g., Chapter 9, Table 9.2">
            </div>
            <div class="form-group">
              <label for="err-desc">Description of Issue or Suggestion</label>
              <textarea id="err-desc" name="Feedback" required placeholder="Describe what you noticed or how a concept could be clearer."></textarea>
            </div>
            <button class="btn btn-primary" type="submit">Send Errata / Feedback</button>
            <div class="form-status" data-form-status aria-live="polite"></div>
          </form>
        </div>
      </section>
    </div>
    """
    return render_layout(
        site=site,
        title=f"{book['title']} — {site['site_title']}",
        description=book["tagline"],
        active_nav="textbooks",
        root_prefix="../../",
        body_html=body,
        extra_head=extra_head,
        extra_scripts=extra_scripts,
        body_style=body_style,
    )


def build_apps_page(site: dict[str, Any]) -> str:
    apps_html = "\n".join(render_app_card(a, "../") for a in site["web_apps"])
    guides_html = ""
    for g in site.get("lms_import_guides", []):
        steps = "".join(f"<li>{esc(s)}</li>" for s in g["steps"])
        ref = ""
        if g.get("reference_url"):
            ref = f'<p style="margin:0.75rem 0 0;font-size:0.88rem;"><a href="{esc(g["reference_url"])}" target="_blank" rel="noopener noreferrer">{esc(g["reference_label"])} &nearr;</a></p>'
        guides_html += f"""
        <details class="lms-accordion">
          <summary>{esc(g['lms'])} Import Instructions</summary>
          <ol>{steps}</ol>
          {ref}
        </details>
        """

    bmc_url = f"https://buymeacoffee.com/{site['buy_me_a_coffee_slug']}"
    body = f"""
    <section class="hero" style="padding:3rem 0;">
      <div class="container">
        <span class="eyebrow">Web Apps Gallery</span>
        <h1>Teaching &amp; Study Web Apps</h1>
        <p class="hero-lead" style="margin-bottom:0;">Practical browser tools for faculty exam preparation, active-recall student studying, and AI-assisted clinical reasoning.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="filter-bar" role="group" aria-label="Filter web apps by audience">
          <button class="filter-btn active" type="button" data-app-filter="all">All Apps</button>
          <button class="filter-btn" type="button" data-app-filter="faculty">For Faculty</button>
          <button class="filter-btn" type="button" data-app-filter="students">For Students</button>
        </div>
        <div class="apps-grid">
          {apps_html}
        </div>
      </div>
    </section>

    <section class="section section-alt" id="lms-import-guide">
      <div class="container" style="max-width:820px;">
        <span class="eyebrow">Exam Converter Documentation</span>
        <h2>LMS Import Instructions</h2>
        <p>After downloading your formatted exam file from the Exam Converter, follow the steps for your learning management system below.</p>
        {guides_html}
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="support-banner">
          <div>
            <h3>Support the Project</h3>
            <p>Enjoying these tools? Help keep them free and support the development of new teaching and study apps.</p>
          </div>
          <a class="btn btn-accent" href="{esc(bmc_url)}" target="_blank" rel="noopener noreferrer">Buy Me a Coffee &nearr;</a>
        </div>
      </div>
    </section>
    """
    return render_layout(
        site=site,
        title=f"Web Apps — {site['site_title']}",
        description="Interactive teaching and study web apps by Susan Wilbanks, PhD.",
        active_nav="apps",
        root_prefix="../",
        body_html=body,
    )


def build_about_page(site: dict[str, Any]) -> str:
    author = site["author"]
    bio_html = "".join(f"<p>{esc(p)}</p>" for p in author["bio_paragraphs"])
    endpoint = site.get("form_endpoint", "")
    email = site["email"]
    bmc_url = f"https://buymeacoffee.com/{site['buy_me_a_coffee_slug']}"

    headshot = author.get("headshot", "")
    portrait_html = (
        f'<img class="about-portrait" src="../{esc(headshot)}" alt="{esc(author["name"])}">'
        if headshot
        else ""
    )

    body = f"""
    <section class="hero" style="padding:3rem 0;">
      <div class="container about-hero-grid">
        {portrait_html}
        <div>
          <span class="eyebrow">About the Author</span>
          <h1>{esc(author['name'])}</h1>
          <p class="hero-lead" style="margin-bottom:0;">{esc(author['role'])} &middot; {esc(author['institution'])} ({esc(author['location'])})</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container" style="display:grid;grid-template-columns:1.25fr 0.9fr;gap:3rem;align-items:start;">
        <div>
          <h2>Teaching &amp; Scholarship</h2>
          {bio_html}
          <div class="callout" style="margin-top:2rem;">
            <h3>Statement of Faith</h3>
            <p style="margin-bottom:0;">{esc(author['statement_of_faith'])}</p>
          </div>
        </div>

        <div id="contact">
          <div class="form-card">
            <span class="eyebrow">Contact</span>
            <h3>Get in Touch</h3>
            <p style="font-size:0.92rem;">For textbook adoption questions, speaking or collaboration inquiries, or feedback on web apps, send a message below or email <a href="mailto:{esc(email)}">{esc(email)}</a>.</p>
            <form data-smart-form data-endpoint="{esc(endpoint)}" data-fallback-email="{esc(email)}" data-subject="Contact Inquiry via susanwilbanks.com">
              <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
              <div class="form-group">
                <label for="c-name">Name</label>
                <input id="c-name" name="Name" type="text" required>
              </div>
              <div class="form-group">
                <label for="c-email">Email</label>
                <input id="c-email" name="Email" type="email" required>
              </div>
              <div class="form-group">
                <label for="c-topic">Topic</label>
                <select id="c-topic" name="Topic">
                  <option>Textbook Adoption / Instructor Guide</option>
                  <option>Web App Feedback or Support</option>
                  <option>Research / Collaboration</option>
                  <option>General Inquiry</option>
                </select>
              </div>
              <div class="form-group">
                <label for="c-msg">Message</label>
                <textarea id="c-msg" name="Message" required></textarea>
              </div>
              <button class="btn btn-primary" type="submit">Send Message</button>
              <div class="form-status" data-form-status aria-live="polite"></div>
            </form>
          </div>

          <div class="callout" style="margin-top:1.5rem;">
            <h4>Support the Project</h4>
            <p style="font-size:0.9rem;">If the web apps or textbook companion resources have been helpful in your courses, you can support ongoing hosting and new tools.</p>
            <a class="btn btn-accent btn-sm" href="{esc(bmc_url)}" target="_blank" rel="noopener noreferrer">Buy Me a Coffee &nearr;</a>
          </div>
        </div>
      </div>
    </section>
    """
    return render_layout(
        site=site,
        title=f"About & Contact — {site['site_title']}",
        description="About Susan Wilbanks, PhD — Department of Kinesiology, Samford University.",
        active_nav="about",
        root_prefix="../",
        body_html=body,
    )


def write_redirect(path: Path, target_url: str, label: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0; url={esc(target_url)}">
  <link rel="canonical" href="{esc(target_url)}">
  <title>Redirecting to {esc(label)}...</title>
</head>
<body>
  <p>Redirecting to <a href="{esc(target_url)}">{esc(label)}</a>...</p>
</body>
</html>
""",
        encoding="utf-8",
    )


def build() -> None:
    site = json.loads((DATA_DIR / "site.json").read_text(encoding="utf-8"))
    books = json.loads((DATA_DIR / "books.json").read_text(encoding="utf-8"))["books"]

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # Ensure fallback SVG covers exist before copying assets
    for b in books:
        ensure_fallback_cover(b)

    # Copy static assets
    shutil.copytree(ASSETS_DIR, DIST_DIR / "assets")

    # Core pages
    (DIST_DIR / "index.html").write_text(build_home(site, books), encoding="utf-8")

    (DIST_DIR / "textbooks").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "textbooks" / "index.html").write_text(build_textbooks_index(site, books), encoding="utf-8")

    for b in books:
        bdir = DIST_DIR / "textbooks" / b["slug"]
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "index.html").write_text(build_book_detail(site, b), encoding="utf-8")

    (DIST_DIR / "apps").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "apps" / "index.html").write_text(build_apps_page(site), encoding="utf-8")

    (DIST_DIR / "about").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "about" / "index.html").write_text(build_about_page(site), encoding="utf-8")

    # Legacy Google Sites URL redirects so old bookmarks never 404
    redirects = [
        ("exam-converter/index.html", "/apps/#exam-converter", "Exam Converter"),
        ("for-students/review-maker-for-students/index.html", "/apps/#review-maker", "Review Maker for Students"),
        ("exam-weaver-for-faculty/lms-import-instructions/index.html", "/apps/#lms-import-guide", "LMS Import Instructions"),
        ("contact/index.html", "/about/#contact", "Contact"),
        ("support-the-project/index.html", "/apps/", "Support the Project"),
    ]
    for rel_path, target, label in redirects:
        write_redirect(DIST_DIR / rel_path, target, label)

    # GitHub Pages custom domain & nojekyll
    (DIST_DIR / "CNAME").write_text(site["domain"] + "\n", encoding="utf-8")
    (DIST_DIR / ".nojekyll").write_text("", encoding="utf-8")

    print(f"[OK] Built static site in {DIST_DIR} ({len(books)} textbook companion hubs + apps + about + legacy redirects).")


if __name__ == "__main__":
    build()
