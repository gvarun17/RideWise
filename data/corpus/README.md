# Document corpus

The corpus is the set of official PDFs (brochures, owner's manuals, spec sheets) that RAG retrieves from. This folder holds only the **manifest**. The PDFs themselves live in `data/raw/` (gitignored), tracked by DVC with a private remote (issue #06), because the repo is public and the documents are copyrighted ([ADR 0004](../../docs/03-technical/adr/0004-permitted-data-only.md)).

## `manifest.csv`
81 rows: a brochure and an owner's manual for each of the 40 seed models, plus the Ather Rizta spec sheet.

| Column | Meaning |
|---|---|
| `doc_id` | `<model_id>--<doc_type>` |
| `source_url`, `url_kind` | `direct`: the official PDF URL found on 2026-12-06. `portal`: the manufacturer's download page; find the model there |
| `local_path` | Where to save the file. Fixed, so scripts can find it |
| `licence_id` | Brand row (L010–L017) in the [licence register](../../docs/04-security-compliance/data-licence-register.md) |
| `status` | `pending` → `downloaded` (set by `scan`), or `unavailable` (manufacturer doesn't publish it; say why in `notes`) |
| `sha256` … `scanned` | Filled by `scan`. `scanned=y` means little extractable text (likely an image scan), so it needs the vision pipeline in Phase 5 |

## How to add documents
Rows with `url_kind=direct` can be fetched by script; `portal` rows need a person to find the PDF link first ([ADR 0011](../../docs/03-technical/adr/0011-scripted-download-of-listed-pdfs.md)).

**1. Download every direct link (script)**
```bash
uv run python -m scripts.corpus download --dry-run    # see what would be fetched
uv run python -m scripts.corpus download              # fetch, then scan automatically
uv run python -m scripts.corpus download --brand Hero # one brand only
```
The script skips files already on disk (`--force` re-downloads), checks robots.txt, waits 3 s between requests to the same site (`--delay`), refuses anything that isn't a real PDF, and saves atomically, so a failed download leaves nothing behind. Failures are listed at the end; the run exits with code 1 if any.

**2. Turn portal rows into direct links (person)**
Open the row's `source_url` (the brand's download page), find the exact model and current variant, copy the PDF's own URL into `source_url`, and change `url_kind` to `direct`. Then run `download` again. If the brand doesn't publish the document, set `status` to `unavailable` with a note. Don't use mirror sites.

**3. Or save a file by hand**
Save it to the row's `local_path`, then run `uv run python -m scripts.corpus scan`. If you add a document that isn't listed, add a row first; `scan` refuses unregistered PDFs.

**4. Finish**
Check each brand's terms once (note anything restrictive in its licence row), then run `uv run python -m scripts.corpus check --min-docs 80`, then `dvc add data/raw && dvc push` (#06).

```bash
uv run python -m scripts.corpus status     # progress per brand
uv run python -m scripts.corpus scan       # after any manual download
uv run python -m scripts.corpus check      # CI runs the test suite version of this
```

**When `download` reports a failure**
| Message | Meaning | What to do |
|---|---|---|
| `HTTP 403` / `HTTP 404` | Site blocks scripts, or the link moved | Open the link in a browser; save by hand or update `source_url` |
| `not a PDF (content-type text/html)` | The link opens a web page, not the file | Find the real PDF link on that page |
| `robots.txt ... disallows` | The site asks scripts not to fetch this path | Download it by hand in the browser, or mark it `unavailable` |
| `ConnectTimeout` / `ConnectError` | Network or site down | Retry later |

## Known gaps (2026-12-06)
- Yamaha: no official owner's-manual page found; check each model page.
- TVS and Bajaj portals list manuals per model and variant; pick the current OBD2B edition.
- The Hero Splendor Plus manual URL is the May 2022 edition; look for a newer one.
- Dominar 400 displacement in the catalogue is flagged `VERIFY`; confirm it from its manual.
