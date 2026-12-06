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

## How to add documents (by hand)
1. Open the row's `source_url` in your browser. On a `portal` row, find the exact model and current variant.
2. Read the site's terms. If they forbid personal reuse, set the row to `unavailable` with a note.
3. Save the PDF to the row's `local_path` (create the folders).
4. Run `uv run python -m scripts.corpus scan` to fill in the hash, pages and text density.
5. If you used a different URL than the one listed, update `source_url`. If you add a document that isn't listed, add a row first. `scan` refuses unregistered PDFs.
6. When all are in: `uv run python -m scripts.corpus check --min-docs 80`, then `dvc add data/raw && dvc push` (#06).

```bash
uv run python -m scripts.corpus status     # progress per brand
uv run python -m scripts.corpus scan       # after downloading
uv run python -m scripts.corpus check      # CI runs the test suite version of this
```

## Known gaps (2026-12-06)
- Yamaha: no official owner's-manual page found; check each model page.
- TVS and Bajaj portals list manuals per model and variant; pick the current OBD2B edition.
- The Hero Splendor Plus manual URL is the May 2022 edition; look for a newer one.
- Dominar 400 displacement in the catalogue is flagged `VERIFY`; confirm it from its manual.
