#!/usr/bin/env python3
"""Generate the Hou Yunfeng static site into the repo root.

Content lives here; layout lives in the render functions below.
Run:  python _build/build.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets", "img")

SITE = {
    "url": "https://houyunfeng.art",
    "name": "Hou Yunfeng",
    "studio": "Hou Yunfeng Studio",
    "city": "Chengdu, China",
    "email": "studio@houyunfeng.art",   # placeholder — confirm before launch
    "year": "2026",
}

WORKS = [
    {
        "id": "001",
        "slug": "whispers-of-light",
        "en": "Whispers of Light",
        "zh": "光的絮语",
        "w": 50, "h": 50, "d": 4,
        "year": 2026,
        "desc": "The first of the series: a blue-violet ground barely lighter than dusk, "
                "with the shadow of a branch laid across it. Painted in thin airbrushed passes, "
                "so the leaves have no edge you can catch with a fingertip — only the soft "
                "dissolve that real shadow keeps on a warm wall.",
    },
    {
        "id": "002",
        "slug": "whispers-of-light-no-2",
        "en": "Whispers of Light No. 2",
        "zh": "光的絮语 No.2",
        "w": 50, "h": 50, "d": 4,
        "year": 2026,
        "desc": "The same window at a paler hour. More white in the ground, the shadow pressed "
                "lower and denser, so the leaves read almost as absence — a shape defined by the "
                "surface that survives them.",
    },
    {
        "id": "003",
        "slug": "whispers-of-light-no-3",
        "en": "Whispers of Light No. 3",
        "zh": "光的絮语 No.3",
        "w": 50, "h": 50, "d": 4,
        "year": 2026,
        "desc": "The series turns green. A sea-glass ground under a wide canopy of leaf shadow, "
                "the same branches as No. 1 held at a different hour of the afternoon.",
    },
    {
        "id": "004",
        "slug": "gathering-azure",
        "en": "Gathering Azure",
        "zh": "青澜拾光",
        "w": 30, "h": 120, "d": 4,
        "year": 2026,
        "desc": "A narrow panel, four times taller than it is wide. Lake blue with three bright "
                "passages where the sun comes through almost unimpeded. Alone on an empty wall it "
                "reads less as a picture than as a shaft of light let into the room.",
    },
    {
        "id": "005",
        "slug": "rose-drift",
        "en": "Rose Drift",
        "zh": "蔷薇漫漫",
        "w": 90, "h": 50, "d": 4,
        "year": 2026,
        "desc": "Rose laid under blue. The shadow crosses the middle of the canvas and loosens at "
                "both ends, so the painting seems to be lit from somewhere outside its own edges.",
    },
    {
        "id": "006",
        "slug": "soft-rose-light",
        "en": "Soft Rose Light",
        "zh": "柔光粉绯",
        "w": 160, "h": 80, "d": 3,
        "year": 2026,
        "desc": "The largest canvas of the seven. Rose at one end, pale yellow through the middle, "
                "green at the other, with a single broad leaf shadow resting across the gradient — "
                "the most literal work in the series, and the calmest.",
    },
    {
        "id": "007",
        "slug": "drifting-gleam",
        "en": "Drifting Gleam",
        "zh": "薇光漫漫",
        "w": 100, "h": 100, "d": 4,
        "year": 2026,
        "desc": "Deep blue-green, and the densest foliage of the series. The leaves crowd the upper "
                "corners and thin toward the centre, leaving a lit clearing in the middle of the canvas.",
    },
]

# Education and exhibition record exactly as supplied by the artist, December 2026.
# Venue names are the artists' own transcriptions; confirm the English forms with him
# before treating any of them as an official title.
EDUCATION = {
    "school": "Yunnan University",
    "school_zh": "云南大学",
    "faculty": "School of Art and Design",
    "studio": "the Second Oil Painting Studio",
    "degree_year": 2012,
    "born": 1988,
    "born_place": "Sichuan",
    "mentor": "Mao Xuhui",
}

EXHIBITIONS = [
    {"year": 2023, "title": "After Landscape", "zh": "风景后",
     "venue": "Kunming Contemporary Art Museum", "city": "Kunming", "kind": "group"},
    {"year": 2022, "title": "The Shock of the Image", "zh": "图像的震撼",
     "venue": "Chengdu Art Museum", "city": "Chengdu", "kind": "group"},
    {"year": 2019, "title": "Gathering and Encounter", "zh": "相聚相遇艺术家作品展",
     "venue": "Shixi Art Space", "city": "Chengdu", "kind": "group"},
    {"year": 2017, "title": "The 8th New Talents and New Works Exhibition", "zh": "第八届新人新作美术作品展",
     "venue": "Sichuan Art Museum", "city": "Chengdu", "kind": "group"},
    {"year": 2014, "title": "Sichuan Young Oil Painters Exhibition", "zh": "四川青年油画展",
     "venue": "Sichuan Art Museum", "city": "Chengdu", "kind": "group"},
    {"year": 2013, "title": "You and I in the Landscape", "zh": "风景中的我和你",
     "venue": "Yuanshengfang Gallery", "city": "Kunming", "kind": "group"},
    {"year": 2012, "title": "Ark 2012: Contemporary University Students Nomination Exhibition", "zh": "2012 之舟当代大学生提名展",
     "venue": "Beijing Modern Art Museum", "city": "Beijing", "kind": "group"},
    {"year": 2012, "title": "Hasty Passages", "zh": "匆匆行色",
     "venue": "Yunnan University Art Museum", "city": "Kunming", "kind": "solo"},
]

ROLE_CAPTIONS = {
    "face": "Full view",
    "wall": "In situ",
    "detail": "Detail",
    "back": "Reverse — signed and titled",
}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def img(work_id, role, width):
    return f"/assets/img/works/{work_id}-{role}-{width}.webp"


def srcset(work_id, role, widths):
    return ", ".join(f"{img(work_id, role, w)} {w}w" for w in widths)


def inches(cm):
    return round(cm / 2.54, 1)


def fmt_in(cm):
    v = inches(cm)
    return f"{v:g}"


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def meta_block(title, desc, path, og_image, kind="website", extra=""):
    url = SITE["url"] + path
    return f"""<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE['url']}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE['url']}{og_image}">{extra}"""


NAV_ITEMS = [
    ("/works/", "Works"),
    ("/about/", "About"),
    ("/lineage/", "Lineage"),
    ("/commissions/", "Commissions"),
    ("/contact/", "Inquire"),
]


def nav(current):
    links = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a>'
        for href, label in NAV_ITEMS
    )
    return f"""<header class="nav" id="nav">
  <div class="wrap nav__inner">
    <a class="wordmark" href="/">Hou&nbsp;Yunfeng <span>— Studio</span></a>
    <button class="nav__toggle" id="navToggle" aria-expanded="false" aria-controls="navLinks">Menu</button>
    <nav class="nav__links" id="navLinks" aria-label="Primary">{links}</nav>
  </div>
</header>"""


def footer():
    return f"""<footer class="footer">
  <div class="wrap">
    <div class="footer__top">
      <div>
        <p class="eyebrow">Hou Yunfeng Studio</p>
        <p class="lede" style="margin-top:16px;max-width:30ch">Original paintings of leaf-shadow light.
        Painted by hand in {SITE['city']}; shipped worldwide.</p>
      </div>
      <div>
        <h4>Studio</h4>
        <ul>
          <li><a href="/works/">Works</a></li>
          <li><a href="/about/">About the artist</a></li>
          <li><a href="/lineage/">Lineage &amp; record</a></li>
          <li><a href="/commissions/">Commissions</a></li>
          <li><a href="/contact/">Inquire</a></li>
        </ul>
      </div>
      <div>
        <h4>Information</h4>
        <ul>
          <li><a href="/commissions/#faq">Shipping &amp; FAQ</a></li>
          <li><a href="/commissions/#care">Care of the work</a></li>
          <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
        </ul>
      </div>
    </div>
    <div class="footer__bottom">
      <span>© {SITE['year']} Hou Yunfeng. All works and images are the property of the artist.</span>
      <span>Made in {SITE['city']}</span>
    </div>
  </div>
</footer>"""


def page(path, title, desc, body, current, og_image, jsonld="", body_class=""):
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
{meta_block(title, desc, path, og_image, extra=jsonld)}
<meta name="theme-color" content="#f7f4ee">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;500&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body class="{body_class}">
{nav(current)}
{body}
{footer()}
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""
    write(path, html)


def write(path, content):
    if path.endswith("/"):
        path = path + "index.html"
    elif not os.path.splitext(path)[1]:
        path = path + "/index.html"
    full = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"  wrote {path}")


# --------------------------------------------------------------------------
# fragments
# --------------------------------------------------------------------------

def work_card(w, lazy=True):
    loading = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f"""<a class="card reveal" href="/works/{w['slug']}/">
  <div class="card__media">
    <img src="{img(w['id'],'crop',900)}" srcset="{srcset(w['id'],'crop',[480,900,1600])}"
         sizes="(max-width:560px) 100vw, (max-width:1080px) 50vw, 33vw"
         alt="{esc(w['en'])} — airbrushed acrylic painting of leaf shadow, {w['w']} × {w['h']} cm"
         width="{w['w']}" height="{w['h']}"{loading}>
  </div>
  <div class="card__body">
    <div>
      <div class="card__title">{esc(w['en'])}</div>
      <span class="card__zh">{w['zh']}</span>
    </div>
    <div class="card__spec">{w['w']} × {w['h']} cm</div>
  </div>
</a>"""


# --------------------------------------------------------------------------
# pages
# --------------------------------------------------------------------------

def build_home():
    hero_work = WORKS[0]
    cards = "\n".join(work_card(w) for w in WORKS)

    body = f"""<main>
<section class="hero">
  <div class="hero__text">
    <p class="eyebrow">Selected works — 2026</p>
    <h1 class="display hero__title">Sunlight,<br>held still.</h1>
    <p class="lede">Airbrushed acrylic paintings of the shadow that leaves cast on a lit surface.
    Seven canvases made this year, each one of one.</p>
    <div>
      <a class="btn btn--solid" href="/works/">View the works <span class="btn__arrow">→</span></a>
    </div>
    <div class="hero__meta">
      <div><p class="eyebrow">Medium</p><p class="small">Acrylic on cotton canvas, airbrushed. No brush marks.</p></div>
      <div><p class="eyebrow">Availability</p><p class="small">All seven works are available. Original, signed on the reverse.</p></div>
    </div>
  </div>
  <div class="hero__media">
    <img src="/assets/img/works/001-hero-1400.webp"
         srcset="/assets/img/works/001-hero-900.webp 900w, /assets/img/works/001-hero-1400.webp 1400w"
         sizes="(max-width:860px) 100vw, 55vw"
         alt="{esc(hero_work['en'])} hanging on a white wall in daylight"
         width="900" height="1216" fetchpriority="high">
    <div class="hero__caption">{esc(hero_work['en'])} · {hero_work['w']} × {hero_work['h']} cm · {hero_work['year']}</div>
  </div>
</section>

<section class="sec" id="works">
  <div class="wrap">
    <div class="sec__head">
      <div>
        <p class="eyebrow">The series</p>
        <h2 class="h2">Seven ways of<br>catching a shadow</h2>
      </div>
      <a class="link-arrow" href="/works/">All works <span>→</span></a>
    </div>
    <div class="works">
{cards}
    </div>
  </div>
</section>

<section class="sec sec--tight" id="studio">
  <div class="wrap">
    <div class="strip">
      <figure class="reveal"><img src="/assets/img/studio/studio-1-1500.webp" alt="Hou Yunfeng airbrushing a canvas in the studio, wearing a respirator" loading="lazy" decoding="async" width="1500" height="2000"></figure>
      <figure class="reveal"><img src="/assets/img/studio/studio-2-1500.webp" alt="Working a leaf shadow into the surface with an airbrush" loading="lazy" decoding="async" width="1500" height="2000"></figure>
      <figure class="reveal"><img src="/assets/img/studio/studio-3-1500.webp" alt="Masking a section of the canvas before spraying" loading="lazy" decoding="async" width="1500" height="2000"></figure>
    </div>
    <div class="split" style="margin-top:clamp(44px,6vw,80px);align-items:start">
      <div>
        <p class="eyebrow">In the studio</p>
        <h2 class="h3" style="margin:12px 0 16px">Sprayed, not brushed</h2>
      </div>
      <div>
        <p>Each work begins with a drawing of light. The shadow is masked off, then sprayed in
        overlapping passes until the edge disappears — the way a shadow does at four in the
        afternoon, when it has no line where it stops.</p>
        <p>Acrylic on cotton canvas, formaldehyde-free and odourless. A respirator is worn because
        the airbrush puts pigment into the air, not because the paint is hazardous to the work
        once it is dry.</p>
        <a class="link-arrow" href="/about/" style="margin-top:8px">About the artist <span>→</span></a>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="artist">
  <div class="wrap">
    <div class="split split--portrait">
      <div class="reveal">
        <img src="/assets/img/studio/portrait-1400.webp" alt="Hou Yunfeng in front of a finished painting"
             loading="lazy" decoding="async" width="1400" height="788">
      </div>
      <div>
        <p class="eyebrow">The artist</p>
        <h2 class="h2" style="margin:12px 0 20px">Hou Yunfeng<br><span class="zh" style="font-size:0.5em">侯云峰</span></h2>
        <p class="lede" style="margin-bottom:22px">A single subject, painted for a decade:
        the light that gets through a tree and lands on a wall.</p>
        <p>Working with an airbrush and acrylic, Hou builds each canvas in thin accumulating passes.
        There is no impasto and no visible hand — only edges soft enough to be mistaken for light
        rather than paint.</p>
        <a class="link-arrow" href="/about/">Read the full biography <span>→</span></a>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--tight" style="border-top:1px solid var(--rule)">
  <div class="wrap">
    <div class="split" style="align-items:end">
      <div>
        <p class="eyebrow">Commissions</p>
        <h2 class="h2" style="margin-top:12px">A painting for<br>a particular wall</h2>
      </div>
      <div>
        <p class="small" style="max-width:42ch">Send a photograph of the room and the window. The commission
        is built around the direction the light actually falls, the palette you live with, and the
        plants you can see from where the work will hang. Four weeks to paint.</p>
        <a class="btn" href="/commissions/">How commissions work <span class="btn__arrow">→</span></a>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="inquire" style="background:var(--ink);color:var(--paper);margin-top:clamp(40px,6vw,80px)">
  <div class="wrap" style="display:flex;justify-content:space-between;align-items:end;gap:40px;flex-wrap:wrap">
    <div>
      <p class="eyebrow" style="color:#9a938a">Enquiries</p>
      <h2 class="h2" style="margin-top:12px;max-width:24ch">Ask about a work,<br>or begin a commission</h2>
    </div>
    <a class="btn btn--light" href="/contact/">Get in touch <span class="btn__arrow">→</span></a>
  </div>
</section>
</main>"""

    jsonld = """
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"WebSite","name":"Hou Yunfeng","url":"https://houyunfeng.art",
"description":"Original airbrushed acrylic paintings of leaf-shadow light by Hou Yunfeng.",
"publisher":{"@type":"Person","name":"Hou Yunfeng","jobTitle":"Painter"}}
</script>"""

    page("/", "Hou Yunfeng — Paintings of Leaf-Shadow Light",
         "Original airbrushed acrylic paintings by Hou Yunfeng: seven one-of-a-kind canvases of "
         "sunlight filtered through leaves. Made in Chengdu, shipped worldwide.",
         body, "/", "/assets/img/og/home.jpg", jsonld)


def build_works_index():
    cards = "\n".join(work_card(w) for w in WORKS)
    body = f"""<main>
<section class="sec sec--tight" style="padding-top:clamp(44px,6vw,80px)">
  <div class="wrap">
    <p class="eyebrow">2026 · Seven works</p>
    <h1 class="display" style="margin:14px 0 22px;max-width:20ch">The series,<br>in full.</h1>
    <p class="lede">All seven canvases painted this year. Each is a single unique work — there are
    no editions, no prints, and no second version of any of them.</p>
  </div>
</section>

<section class="sec" style="padding-top:clamp(24px,4vw,48px)">
  <div class="wrap">
    <div class="works">
{cards}
    </div>
    <div style="margin-top:clamp(48px,7vw,90px);padding-top:34px;border-top:1px solid var(--rule);display:flex;justify-content:space-between;gap:30px;flex-wrap:wrap;align-items:baseline">
      <p class="small" style="max-width:44ch;margin:0">Sizes are given in centimetres (height × width).
      All works are unframed and gallery-wrapped, with the sides painted — they can be hung as they are.</p>
      <a class="link-arrow" href="/contact/">Enquire about availability <span>→</span></a>
    </div>
  </div>
</section>
</main>"""

    page("/works/", "Works — Hou Yunfeng",
         "All seven paintings of the 2026 series: blue, teal and rose canvases of leaf-shadow light. "
         "Unique original works, 50 × 50 cm to 160 × 80 cm.",
         body, "/works/", "/assets/img/og/works.jpg")


ROLE_FILES = {
    "face": ("crop", 1600),
    "wall": ("wall", 1500),
    "detail": ("detail", 1300),
    "back": ("back", 1000),
}


def figure(w, role):
    kind, width = ROLE_FILES[role]
    alt = {
        "face": f"{w['en']} — the full canvas, {w['w']} × {w['h']} cm",
        "wall": f"{w['en']} hung on a wall, showing the scale in a room",
        "detail": f"Close detail of the sprayed surface in {w['en']}",
        "back": f"The reverse of {w['en']}, signed and titled by the artist",
    }[role]
    # the first image must be there immediately; the rest can stream in
    loading = '' if role == "face" else ' loading="lazy"'
    priority = ' fetchpriority="high"' if role == "face" else ""
    return f"""      <figure class="reveal">
        <img src="{img(w['id'], kind, width)}" alt="{esc(alt)}"
             decoding="async"{loading}{priority}>
        <figcaption>{ROLE_CAPTIONS[role]}</figcaption>
      </figure>"""


def build_work(w, idx):
    prev_w = WORKS[(idx - 1) % len(WORKS)]
    next_w = WORKS[(idx + 1) % len(WORKS)]

    lead = figure(w, "face")
    rest = "\n".join(figure(w, role) for role in ("wall", "detail", "back"))

    images_ld = ", ".join(
        f'"{SITE["url"]}{img(w["id"], kind, width)}"'
        for kind, width in (("crop", 1600), ("wall", 1500), ("detail", 1300))
    )

    jsonld = f"""
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"VisualArtwork",
"name":{json.dumps(w['en'])},
"alternateName":{json.dumps(w['zh'])},
"url":"{SITE['url']}/works/{w['slug']}/",
"image":[{images_ld}],
"description":{json.dumps(w['desc'])},
"creator":{{"@type":"Person","name":"Hou Yunfeng","url":"{SITE['url']}/about/"}},
"dateCreated":"{w['year']}",
"artform":"Painting",
"artMedium":"Acrylic",
"artworkSurface":"Canvas",
"material":"Acrylic on cotton canvas",
"width":{{"@type":"QuantitativeValue","value":{w['w']},"unitCode":"CMT"}},
"height":{{"@type":"QuantitativeValue","value":{w['h']},"unitCode":"CMT"}},
"isFamilyFriendly":true}}
</script>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
{{"@type":"ListItem","position":1,"name":"Home","item":"{SITE['url']}/"}},
{{"@type":"ListItem","position":2,"name":"Works","item":"{SITE['url']}/works/"}},
{{"@type":"ListItem","position":3,"name":{json.dumps(w['en'])}}}]}}
</script>"""

    spec_rows = f"""<tr><th>Year</th><td>{w['year']}</td></tr>
      <tr><th>Dimensions</th><td>{w['w']} × {w['h']} cm &nbsp;·&nbsp; {fmt_in(w['w'])} × {fmt_in(w['h'])} in</td></tr>
      <tr><th>Depth</th><td>{w['d']} cm &nbsp;·&nbsp; {fmt_in(w['d'])} in</td></tr>
      <tr><th>Medium</th><td>Acrylic on cotton canvas, airbrushed</td></tr>
      <tr><th>Edition</th><td>Unique work, 1 of 1</td></tr>
      <tr><th>Signature</th><td>Signed and titled on the reverse</td></tr>
      <tr><th>Framing</th><td>Unframed · gallery-wrapped, sides painted</td></tr>
      <tr><th>Availability</th><td>Available — price on request</td></tr>"""

    body = f"""<main>
<div class="wrap">
  <div class="work-hero">
    <div class="work-lead">
{lead}
    </div>
    <div class="work-info">
      <p class="eyebrow">No. {w['id']} · {w['year']}</p>
      <h1 class="h2 work-title">{esc(w['en'])}</h1>
      <p class="work-zh">{w['zh']}</p>
      <p class="work-desc">{esc(w['desc'])}</p>
      <table class="specs"><tbody>
      {spec_rows}
      </tbody></table>
      <div class="work-actions">
        <a class="btn btn--solid" href="/contact/?work={w['slug']}">Enquire about this work <span class="btn__arrow">→</span></a>
        <a class="btn" href="/commissions/">Commission something similar</a>
      </div>
      <p class="small">Ships from {SITE['city']} in 5–7 days, insured and tracked.
      Framed or rolled in a tube — <a href="/commissions/#faq" style="border-bottom:1px solid var(--rule)">details</a>.</p>
    </div>
    <div class="work-rest">
{rest}
    </div>
  </div>

  <nav class="work-nav" aria-label="Works navigation">
    <a href="/works/{prev_w['slug']}/"><span class="dir">← Previous</span>{esc(prev_w['en'])}</a>
    <a href="/works/" style="align-self:center">All works</a>
    <a href="/works/{next_w['slug']}/" style="text-align:right"><span class="dir">Next →</span>{esc(next_w['en'])}</a>
  </nav>
</div>
</main>"""

    page(f"/works/{w['slug']}/",
         f"{w['en']} — {w['w']} × {w['h']} cm — Hou Yunfeng",
         f"{w['desc'][:150]}… Original acrylic painting, {w['w']} × {w['h']} cm, {w['year']}.",
         body, "/works/", f"/assets/img/og/{w['id']}.jpg", jsonld)


def build_about():
    jsonld = f"""
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Person","name":"Hou Yunfeng",
"alternateName":"侯云峰","jobTitle":"Painter","url":"{SITE['url']}/about/",
"image":"{SITE['url']}/assets/img/studio/portrait-1400.webp",
"description":"Chinese painter working with an airbrush on canvas; his subject is the shadow that leaves cast on a lit surface.",
"address":{{"@type":"PostalAddress","addressLocality":"Chengdu","addressCountry":"CN"}},
"alumniOf":{{"@type":"CollegeOrUniversity","name":"Yunnan University",
"department":{{"@type":"Organization","name":"School of Art and Design, Second Oil Painting Studio"}}}},
"knowsAbout":["acrylic painting","airbrush","biophilic art","light and shadow","’85 New Wave","Yunnan contemporary art"]}}
</script>"""

    body = f"""<main>
<section class="sec sec--tight" style="padding-top:clamp(44px,6vw,84px)">
  <div class="wrap">
    <p class="eyebrow">About</p>
    <h1 class="display" style="margin:16px 0 8px;max-width:24ch">Hou Yunfeng</h1>
    <p class="zh" style="font-size:1.5rem;margin:0 0 34px">侯云峰</p>
  </div>
</section>

<section class="sec" style="padding-top:0">
  <div class="wrap">
    <div class="split split--portrait" style="align-items:start">
      <div class="reveal">
        <img src="/assets/img/studio/about-portrait-1400.webp" alt="Hou Yunfeng airbrushing a canopy of leaves in the studio"
             width="1400" height="1867">
        <p class="small" style="margin-top:10px">The studio, Chengdu. Photograph by the artist.</p>
      </div>
      <div>
        <p class="lede" style="max-width:38ch;margin-bottom:26px">One subject, held for a decade:
        the light that reaches a wall after passing through a tree.</p>

        <p>Hou Yunfeng was born in Sichuan in 1988 and studied painting at Yunnan University’s
        Second Oil Painting Studio, where his tutor was Mao Xuhui; he graduated in 2012. For the
        decade that followed he showed in museums and galleries across China — Kunming, Chengdu,
        Beijing — painting in a register far louder than the work you see here.</p>

        <p>The paintings on this site began as a private exercise in 2026 — an attempt to paint
        something he had only ever noticed in passing: the few minutes in the late afternoon when
        leaf shadow on a white wall becomes the most interesting object in a room. Seven canvases
        later it had become the whole practice.</p>

        <p>Technically the work is unusual. The shadow is laid down with an airbrush rather than a
        brush, in many thin passes, so the pigment sits on the canvas without texture. There is no
        impasto to catch the light, and no visible stroke: at the right distance the surface stops
        reading as paint and starts reading as shadow.</p>

        <p>The canvases are stretched by hand on 3–4 cm frames with the sides painted, so they can
        be hung without a frame — the way he intends them to be seen.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--tight">
  <div class="wrap">
    <div class="sec__head">
      <div>
        <p class="eyebrow">Lineage</p>
        <h2 class="h2">Taught to look outdoors</h2>
      </div>
    </div>
    <div class="split split--lineage">
      <figure class="reveal" style="margin:0">
        <img src="/assets/img/studio/maoxuhui-1440.webp"
             srcset="/assets/img/studio/maoxuhui-720.webp 720w, /assets/img/studio/maoxuhui-1440.webp 1440w"
             sizes="(max-width: 760px) 92vw, 620px"
             alt="Mao Xuhui seated in his Kunming studio, writing in a monograph held open on his knee, while Hou Yunfeng watches"
             loading="lazy" decoding="async" width="1440" height="1800">
        <figcaption class="small" style="margin-top:10px">Mao Xuhui inscribing a monograph for
        the artist. Kunming, December 2026.</figcaption>
      </figure>
      <div>
        <p>Mao Xuhui led the Southwest Art Group and its New Figurative exhibitions from 1985 to
        1989 — the current that became known as the ’85 New Wave — and taught at Yunnan
        University from 2001 to 2016, which is where Hou Yunfeng studied with him, graduating
        from the Second Oil Painting Studio in 2012.</p>

        <p>What passed to a student was less a style than a habit: working from what is actually
        in front of you, for as long as it takes. The leaf shadows in this series are that habit
        pointed at one problem for a decade.</p>

        <p style="margin-top:26px"><a class="link-arrow" href="/lineage/">The Guishan line,
        and the full exhibition record <span>→</span></a></p>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--tight">
  <div class="wrap">
    <div class="sec__head">
      <div>
        <p class="eyebrow">Process</p>
        <h2 class="h2">Four passes, one shadow</h2>
      </div>
    </div>
    <div class="strip">
      <figure class="reveal"><img src="/assets/img/studio/studio-1-1500.webp" alt="Airbrushing a canopy of leaves in the studio" loading="lazy" decoding="async" width="1500" height="2000"></figure>
      <figure class="reveal"><img src="/assets/img/studio/studio-2-1500.webp" alt="Refining the edge of a leaf shadow with a fine airbrush" loading="lazy" decoding="async" width="1500" height="2000"></figure>
      <figure class="reveal"><img src="/assets/img/studio/studio-3-1500.webp" alt="Masking the canvas before the next pass" loading="lazy" decoding="async" width="1500" height="2000"></figure>
    </div>
    <div class="split" style="margin-top:clamp(36px,5vw,60px);align-items:start">
      <div>
        <p class="small">Every canvas is painted upright, on the easel, in the same room it was
        imagined for — a studio with a window on the west side, so the light in the room and the
        light in the painting move together through the afternoon.</p>
      </div>
      <div>
        <p class="small">A respirator is worn because an airbrush puts fine pigment into the air.
        The acrylic itself is formaldehyde-free and odourless once dry, and each work is finished
        with a matte varnish that keeps the surface from reflecting.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--tight" style="border-top:1px solid var(--rule)">
  <div class="wrap" style="display:flex;justify-content:space-between;align-items:baseline;gap:30px;flex-wrap:wrap">
    <p class="h3" style="margin:0;max-width:24ch">See the work, or ask about a commission.</p>
    <div style="display:flex;gap:12px;flex-wrap:wrap">
      <a class="btn" href="/works/">The series <span class="btn__arrow">→</span></a>
      <a class="btn btn--solid" href="/contact/">Inquire <span class="btn__arrow">→</span></a>
    </div>
  </div>
</section>
</main>"""

    page("/about/", "About Hou Yunfeng — Painter of Leaf-Shadow Light",
         "Hou Yunfeng (b. 1988, Sichuan) paints the shadow that leaves cast on a lit surface, "
         "using an airbrush and acrylic on canvas. Graduated from Yunnan University's Second Oil "
         "Painting Studio in 2012, under Mao Xuhui.",
         body, "/about/", "/assets/img/og/about.jpg", jsonld)


def build_lineage():
    jsonld = f"""
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Person","name":"Hou Yunfeng",
"alternateName":"侯云峰","jobTitle":"Painter","url":"{SITE['url']}/lineage/",
"image":"{SITE['url']}/assets/img/studio/portrait-1400.webp",
"birthDate":"1988","birthPlace":{{"@type":"Place","name":"Sichuan, China"}},
"alumniOf":{{"@type":"CollegeOrUniversity","name":"Yunnan University",
"department":{{"@type":"Organization","name":"School of Art and Design, Second Oil Painting Studio"}}}},
"knowsAbout":["airbrush painting","Guishan","Yunnan contemporary art","’85 New Wave","Southwest Art Group"],
"subjectOf":{{"@type":"WebPage","name":"The Guishan Lineage","url":"{SITE['url']}/lineage/"}}}}
</script>"""

    rows = "\n".join(
        f"""      <li class="cv__row">
        <span class="cv__year">{e['year']}</span>
        <span class="cv__body">
          <span class="cv__title">{esc(e['title'])}{' — solo' if e['kind'] == 'solo' else ''}</span>
          <span class="cv__zh">{esc(e['zh'])}</span>
          <span class="cv__venue">{esc(e['venue'])}, {esc(e['city'])}</span>
        </span>
      </li>"""
        for e in EXHIBITIONS
    )

    body = f"""<main>
<section class="sec sec--tight" style="padding-top:clamp(44px,6vw,84px);padding-bottom:0">
  <div class="wrap wrap--narrow">
    <p class="eyebrow">Lineage</p>
    <h1 class="display" style="margin:16px 0 20px;max-width:26ch">The Guishan Lineage</h1>
    <p class="lede" style="max-width:52ch">Hou Yunfeng graduated from the Second Oil Painting
    Studio at Yunnan University in 2012, under Mao Xuhui. That studio is part of a teaching line
    with a fixed address in the countryside: a stone village in the Guishan hills south of
    Kunming.</p>
  </div>
</section>

<section class="sec" style="padding:clamp(26px,3.4vw,44px) 0 0">
  <div class="wrap wrap--narrow prose">
    <h2 class="h3" style="margin:0 0 14px">A line that begins in a stone village</h2>
    <p>In 1979 Mao Xuhui went looking for a village in the Guishan hills with Zhang Xiaogang and
    Ye Yongqing. They found Nuohei — a Yi settlement where the houses, the lanes and the walls are
    all built from stone, and even the roof tiles are cut slate. What struck them was not the
    scenery but its hardness: an old, poor, mineral place that none of the painting language they
    had been taught could describe.</p>

    <p>The first body of work to come out of it was <em>Guishan Series</em>, painted in 1982, the
    year Mao Xuhui left art school. Guishan stayed in his work from then on, returning whenever
    the urban subjects of his other series had run their course.</p>

    <h2 class="h3" style="margin:clamp(34px,5vw,52px) 0 14px">Teaching made into a habit</h2>
    <p>Mao Xuhui taught at Yunnan University's School of Art and Design from 2001 to 2016. The
    school set up a painting programme in 2004, and he took on its first intake. In September 2006
    he went back to Guishan with a group of students; the trip was repeated every year after that
    and became his standing teaching practice. He came to call those students <em>Yunnan Seeds</em>
    — painters who had grown up closer to the land than his own generation had, and whose work he
    wanted to bring into a contemporary conversation without sanding that origin off.</p>

    <p>The method was never about landscape as a subject. It was about the discipline of working
    from what is actually in front of you: how light lands on a specific wall at a specific hour,
    changing faster than you can remember it. That is the same demand the leaf shadows in Hou
    Yunfeng's own paintings make.</p>

    <h2 class="h3" style="margin:clamp(34px,5vw,52px) 0 14px">Named in public, 2020</h2>
    <p>In July 2020 Tang Contemporary Art in Bangkok mounted <em>Guishan — Mao Xuhui and His
    Students</em>, the first exhibition to treat this teaching line itself as the subject. Seven
    of his students showed: Ma Dan, Li Rui, Xun Guipin, Wang Rui, Su Bin, Liu Renxian and Liu
    Chunliu. It is the clearest public record of who came through the studio in those years.</p>

    <h2 class="h3" style="margin:clamp(34px,5vw,52px) 0 14px">Where Hou Yunfeng sits in it</h2>
    <p>Hou Yunfeng was born in Sichuan in 1988 and entered the same school, in the Second Oil
    Painting Studio — the studio Su Bin had left in 2009 — and graduated in 2012 with Mao Xuhui as
    his tutor. His graduation solo, <em>Hasty Passages</em>, opened at the Yunnan University Art
    Museum that same year.</p>

    <p>What followed was a decade of group exhibitions in Kunming, Chengdu and Beijing, including
    the Kunming Contemporary Art Museum, the Chengdu Art Museum and the Sichuan Art Museum. The
    paintings on this site are the first series he has made since, and the first he has shown on
    their own.</p>

    <p>None of that is what a student inherits. What carries across a studio is smaller and more
    durable: the willingness to sit in front of one thing until it gives up its actual appearance,
    rather than the appearance you already know how to paint.</p>

    <div class="facts">
      <div><dt>Born</dt><dd>1988, Sichuan</dd></div>
      <div><dt>Education</dt><dd>Yunnan University, School of Art and Design —
      Second Oil Painting Studio, 2012</dd></div>
      <div><dt>Tutor</dt><dd>Mao Xuhui</dd></div>
      <div><dt>First solo</dt><dd><em>Hasty Passages</em>, Yunnan University Art Museum, 2012</dd></div>
      <div><dt>Most recent</dt><dd><em>After Landscape</em>, Kunming Contemporary Art Museum, 2023</dd></div>
    </div>
  </div>
</section>

<section class="sec" style="padding-top:clamp(26px,4vw,46px)">
  <div class="wrap wrap--narrow">
    <figure class="reveal" style="margin:0;max-width:620px">
      <img src="/assets/img/studio/maoxuhui-hou-1440.webp"
           srcset="/assets/img/studio/maoxuhui-hou-720.webp 720w, /assets/img/studio/maoxuhui-hou-1440.webp 1440w"
           sizes="(max-width: 760px) 92vw, 620px"
           alt="Mao Xuhui in a flat cap and plaid jacket and Hou Yunfeng in a tan work jacket, standing side by side in a studio, in front of a large painting of a figure working at an easel outdoors"
           loading="lazy" decoding="async" width="1440" height="1800">
      <figcaption class="small" style="margin-top:10px">Mao Xuhui and Hou Yunfeng.
      Kunming, December 2026.</figcaption>
    </figure>
  </div>
</section>

<section class="sec sec--tight" style="border-top:1px solid var(--rule)">
  <div class="wrap wrap--narrow">
    <div class="sec__head">
      <div>
        <p class="eyebrow">Selected exhibitions</p>
        <h2 class="h2">Record</h2>
      </div>
    </div>
    <ol class="cv">
{rows}
    </ol>
    <p class="small" style="margin-top:26px;max-width:52ch">Venue names are given in English as
    transcribed by the studio. Earlier work can be seen on request.</p>
  </div>
</section>

<section class="sec sec--tight" style="border-top:1px solid var(--rule)">
  <div class="wrap wrap--narrow">
    <p class="h3" style="margin:0 0 24px">The short version, or the work.</p>
    <div style="display:flex;gap:12px;flex-wrap:wrap">
      <a class="btn" href="/about/">About the artist <span class="btn__arrow">→</span></a>
      <a class="btn btn--solid" href="/works/">The series <span class="btn__arrow">→</span></a>
    </div>
  </div>
</section>
</main>"""

    page("/lineage/", "The Guishan Lineage — Hou Yunfeng and Mao Xuhui",
         "Hou Yunfeng studied at Yunnan University's Second Oil Painting Studio under Mao Xuhui, "
         "graduating in 2012. The Guishan teaching line, from the 1979 stone village to the 2020 "
         "Tang exhibition, and the artist's exhibition record.",
         body, "/lineage/", "/assets/img/og/lineage.jpg", jsonld)


def build_commissions():
    steps = [
        ("01", "Send the room", "A photograph of the wall, and of the window that lights it. "
                                "Phone photos are fine — daylight is what matters."),
        ("02", "Agree the light", "Which direction the shadow should fall, and how hard. "
                                  "If the window is to the right of the wall, the painting is usually lit from the right."),
        ("03", "Fix the nine details", "Size, palette, plant, composition, frame, shipping method, "
                                       "and the two dates. Confirmed in writing before paint is mixed."),
        ("04", "Painting", "Four weeks. Two photographs are sent at the halfway point, "
                           "so nothing arrives as a surprise."),
        ("05", "Framing, if wanted", "Unframed by default. A frame adds 7–10 working days and is quoted separately."),
        ("06", "Shipping", "Stretched and crated, or taken off the frame and rolled in a tube. "
                           "Insured and tracked either way."),
    ]
    steps_html = "\n".join(
        f"""      <div class="step">
        <div class="step__num">{n}</div>
        <div><h3>{t}</h3><p>{d}</p></div>
      </div>"""
        for n, t, d in steps
    )

    faqs = [
        ("Is each painting an original?",
         "Yes. Every work is painted once, by hand, and is the only version that will exist. "
         "There are no prints, no reproductions and no second edition. Each canvas is signed and "
         "titled on the reverse, and a photograph of the reverse is supplied with the work."),
        ("What is it painted with?",
         "Acrylic on cotton canvas, applied with an airbrush over many thin passes. The paint is "
         "formaldehyde-free and odourless once dry. The surface is finished with a matte varnish "
         "so it does not throw reflections under a spotlight."),
        ("How are the edges finished?",
         "Gallery-wrapped: the canvas is stretched over a 3–4 cm wooden frame and the sides are "
         "painted to continue the image. The work can be hung without a frame."),
        ("Will the colour match what I see on screen?",
         "Not exactly — screens vary, and a painting changes with the light in your room. If you "
         "are close to buying, ask and a short video of the work in daylight will be sent before "
         "payment."),
        ("How is a painting shipped?",
         "Two options. Stretched and crated: arrives ready to hang. Rolled in a tube: the canvas is "
         "taken off the frame, which is cheaper to ship and how large works usually travel — a local "
         "framer re-stretches it on arrival. Both are insured and tracked."),
        ("Do you ship internationally?",
         f"Yes, from {SITE['city']}. Import duty and local taxes are the buyer’s responsibility and "
         "are not included in the price. A commercial invoice is supplied for customs."),
        ("How long does it take?",
         "Works in the series ship within 5–7 days. A commission is four weeks of painting, plus "
         "7–10 working days if a frame is required, plus transit."),
        ("What if it arrives damaged?",
         "Photograph the crate and the canvas before signing for delivery if anything looks wrong. "
         "Send the photographs within seven days of arrival and the work will be repaired, replaced "
         "or refunded in full."),
        ("Can I commission a size that is not in the series?",
         "Yes. Commissions are priced by size and complexity; send the wall dimensions and a "
         "quotation follows. There is no fixed catalogue of sizes."),
    ]
    faq_html = "\n".join(
        f"""    <details>
      <summary>{q}</summary>
      <div class="answer"><p>{a}</p></div>
    </details>"""
        for q, a in faqs
    )

    jsonld = f"""
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{",".join(
    '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}' % (json.dumps(q), json.dumps(a))
    for q, a in faqs)}]}}
</script>"""

    body = f"""<main>
<section class="sec sec--tight" style="padding-top:clamp(44px,6vw,84px)">
  <div class="wrap">
    <p class="eyebrow">Commissions</p>
    <h1 class="display" style="margin:16px 0 26px;max-width:22ch">A painting for<br>a particular wall.</h1>
    <p class="lede">Most commissions begin with a photograph of a room. The light in this work is
    specific — it has a direction, an hour and a colour — so the painting is built around the
    window you actually have.</p>
  </div>
</section>

<section class="sec" style="padding-top:0">
  <div class="wrap">
    <div class="steps">
{steps_html}
    </div>
  </div>
</section>

<section class="sec sec--tight" style="border-top:1px solid var(--rule)" id="details">
  <div class="wrap">
    <div class="split" style="align-items:start">
      <div>
        <p class="eyebrow">What to send</p>
        <h2 class="h2" style="margin:12px 0 22px">Six things,<br>one photograph</h2>
        <p class="small">Nothing here is mandatory. If you would rather leave the decisions to the
        painter, say so — a fully free commission is also possible, and often the best of them.</p>
      </div>
      <div>
        <ul class="notes">
          <li><strong>Size.</strong> The wall, in centimetres or inches, including how high the work will hang.</li>
          <li><strong>Palette.</strong> Cool or warm; and if you have a colour in the room to answer, name it.</li>
          <li><strong>Plant.</strong> Whether a particular leaf matters — a fig, a maple, an olive — or the painter chooses.</li>
          <li><strong>Composition.</strong> Portrait or landscape, and whether the shadow should cross or sit to one side.</li>
          <li><strong>Light direction.</strong> Where the window is relative to the wall. This is the one that decides everything.</li>
          <li><strong>Shipping.</strong> Framed and crated, or rolled in a tube.</li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="care">
  <div class="wrap">
    <div class="split" style="align-items:start">
      <div>
        <p class="eyebrow">Care</p>
        <h2 class="h3" style="margin:12px 0 16px">Keeping the light</h2>
      </div>
      <div>
        <p class="small">Keep the canvas out of direct sun — acrylic is stable, but years of UV will
        shift the palest passages first. Dust with a dry, soft brush; never a damp cloth, and never
        solvent. If the work is rolled for transport, have it re-stretched within a month so the
        canvas does not take a set.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec sec--tight" id="faq" style="border-top:1px solid var(--rule)">
  <div class="wrap">
    <div class="sec__head">
      <div>
        <p class="eyebrow">Questions</p>
        <h2 class="h2">Shipping &amp; practicalities</h2>
      </div>
    </div>
    <div class="faq">
{faq_html}
    </div>
    <div style="margin-top:44px;display:flex;gap:12px;flex-wrap:wrap">
      <a class="btn btn--solid" href="/contact/">Ask a question <span class="btn__arrow">→</span></a>
      <a class="btn" href="/works/">See the works</a>
    </div>
  </div>
</section>
</main>"""

    page("/commissions/", "Commissions & Shipping — Hou Yunfeng",
         "How a commissioned painting of leaf-shadow light is made: what to send, nine details to "
         "agree, four weeks to paint. Shipping, framing and care explained.",
         body, "/commissions/", "/assets/img/og/commissions.jpg", jsonld)


def build_contact():
    subjects = [f"{w['en']} ({w['w']} × {w['h']} cm)" for w in WORKS]
    options = "".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in subjects)
    options += '<option value="A commission">A commission</option><option value="Something else">Something else</option>'

    body = f"""<main>
<section class="sec sec--tight" style="padding-top:clamp(44px,6vw,84px)">
  <div class="wrap">
    <div class="split" style="align-items:start">
      <div>
        <p class="eyebrow">Inquire</p>
        <h1 class="display" style="margin:16px 0 22px;max-width:18ch">Tell us about<br>the wall.</h1>
        <p class="lede" style="margin-bottom:30px">Whether it is one of the seven works or a
        commission, a reply comes within two working days, usually with more photographs.</p>
        <table class="specs" style="max-width:420px"><tbody>
          <tr><th>Email</th><td><a href="mailto:{SITE['email']}" style="border-bottom:1px solid var(--rule)">{SITE['email']}</a></td></tr>
          <tr><th>Studio</th><td>{SITE['city']}</td></tr>
          <tr><th>Reply time</th><td>Within 2 working days</td></tr>
          <tr><th>Languages</th><td>English · 中文</td></tr>
        </tbody></table>
        <p class="small" style="margin-top:30px;max-width:38ch">Prefer to talk it through? Say so in the
        message and a fifteen-minute call is proposed, with two or three works put in daylight
        for you to see.</p>
      </div>
      <div>
        <form class="form" id="inquiryForm" novalidate>
          <div class="form__row">
            <div class="field">
              <label for="name">Name</label>
              <input id="name" name="name" type="text" autocomplete="name" required>
            </div>
            <div class="field">
              <label for="email">Email</label>
              <input id="email" name="email" type="email" autocomplete="email" required>
            </div>
          </div>
          <div class="form__row">
            <div class="field">
              <label for="country">Country</label>
              <input id="country" name="country" type="text" autocomplete="country-name">
            </div>
            <div class="field">
              <label for="subject">Interested in</label>
              <select id="subject" name="subject">{options}</select>
            </div>
          </div>
          <div class="field">
            <label for="message">Message</label>
            <textarea id="message" name="message" rows="5" required
              placeholder="The wall, the light, the room — or just a question about a work."></textarea>
          </div>
          <div class="hp" aria-hidden="true">
            <label for="company">Company</label>
            <input id="company" name="company" type="text" tabindex="-1" autocomplete="off">
          </div>
          <div style="display:flex;align-items:center;gap:20px;flex-wrap:wrap">
            <button class="btn btn--solid" type="submit" id="submitBtn">Send enquiry <span class="btn__arrow">→</span></button>
            <span class="form__status" id="formStatus" role="status" aria-live="polite"></span>
          </div>
          <p class="form__note">Your details are used only to answer this enquiry. No list, no forwarding, no marketing.</p>
        </form>
      </div>
    </div>
  </div>
</section>
</main>"""

    page("/contact/", "Inquire — Hou Yunfeng",
         "Enquire about a painting, or begin a commission. Reply within two working days. "
         "English and 中文. Studio in Chengdu, shipping worldwide.",
         body, "/contact/", "/assets/img/og/contact.jpg")


def build_static():
    urls = ["/", "/works/", "/about/", "/lineage/", "/commissions/", "/contact/"]
    urls += [f"/works/{w['slug']}/" for w in WORKS]
    body = "".join(
        f"<url><loc>{SITE['url']}{u}</loc><changefreq>{'weekly' if u in ('/', '/works/') else 'monthly'}</changefreq>"
        f"<priority>{'1.0' if u == '/' else ('0.9' if u.startswith('/works') else '0.7')}</priority></url>"
        for u in urls
    )
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
               f"{body}</urlset>\n")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(sitemap)
    print("  wrote sitemap.xml")

    robots = (f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url']}/sitemap.xml\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(robots)
    print("  wrote robots.txt")

    favicon = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" fill="#f7f4ee"/>
<g fill="#2f5d57" opacity="0.9">
<ellipse cx="24" cy="22" rx="7" ry="4" transform="rotate(-28 24 22)"/>
<ellipse cx="40" cy="27" rx="6" ry="3.4" transform="rotate(18 40 27)"/>
<ellipse cx="22" cy="38" rx="5.4" ry="3" transform="rotate(12 22 38)"/>
<ellipse cx="38" cy="44" rx="6.6" ry="3.6" transform="rotate(-32 38 44)"/>
</g></svg>"""
    with open(os.path.join(ROOT, "favicon.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(favicon)
    print("  wrote favicon.svg")


def main():
    print("building:")
    build_home()
    build_works_index()
    for i, w in enumerate(WORKS):
        build_work(w, i)
    build_about()
    build_lineage()
    build_commissions()
    build_contact()
    build_static()
    print("done")


if __name__ == "__main__":
    main()
