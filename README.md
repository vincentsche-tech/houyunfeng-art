# houyunfeng.art

The studio site for **Hou Yunfeng (侯云峰)** — seven airbrushed acrylic paintings of
leaf-shadow light, made in Chengdu in 2026.

Static site. No framework, no build step at deploy time: the HTML in the repo root
*is* the site. Deployed on Vercel from `main`.

```
/                    home
/works/              the seven works
/works/<slug>/       one work, with specs and enquiry
/about/              biography and process
/commissions/        how a commission works + shipping FAQ
/contact/            enquiry form
/api/inquire         serverless function that emails the enquiry
```

## Editing content

Text lives in `_build/build.py` (the `WORKS` list and the page functions). Change it,
then regenerate:

```bash
python _build/build.py        # rewrites index.html, works/, about/ …
python _build/make_og.py      # 1200×630 share cards -> assets/img/og/
```

`_build/` is excluded from the deployment by `.vercelignore`; it is source, not output.

## Images

Originals stay outside this repo (in the artist's material folder). Three scripts turn
them into what the site serves:

| script | what it does |
|---|---|
| `_build/optimize_images.py` | picks the chosen shot per work, writes WebP at 480/900/1800 |
| `_build/crop_faces.py` | detects the canvas inside each photo and writes a tight crop, plus the hero framing |
| `_build/make_og.py` | branded 1200×630 cards for sharing |

Each work ships four images — full view, in situ, detail, and the signed reverse —
because a buyer deciding on an original wants to see all four.

## The enquiry form

`api/inquire.js` posts to Resend. Set these in Vercel → Settings → Environment Variables:

| variable | value |
|---|---|
| `RESEND_API_KEY` | `re_…` from resend.com |
| `INQUIRY_TO` | the inbox that should receive enquiries |
| `INQUIRY_FROM` | a verified sender, e.g. `Enquiries <site@houyunfeng.art>` |

Until they are set the endpoint answers 503 and the form falls back to a `mailto:` link,
so the page never silently swallows a message.

## Local preview

```bash
python _build/serve.py 8900 .     # then open http://127.0.0.1:8900
```

Use the threaded server, not `python -m http.server`: the single-threaded one stalls on
the large WebP files and the page renders with blank images.
