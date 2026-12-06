# ADR 0011: Scripted download of listed official PDFs
**Status:** Accepted (2026-12-06). Supersedes the "download by hand" part of [ADR 0004](0004-permitted-data-only.md); the rest of 0004 still stands.
**Context:** Downloading about 80 brochures and manuals by hand is slow and error-prone (wrong file names, HTML pages saved as `.pdf`). The concern behind "by hand" was scraping: crawling sites and pulling content the publisher didn't offer for download.
**Decision:** A script may download a document only when **all** of these hold:
- its exact URL is listed in `data/corpus/manifest.csv` and points at the manufacturer's (or its CDN's) official PDF, published for public download;
- the brand has a licence register row and its terms have been checked;
- robots.txt allows the path (if robots.txt can't be read, the file is skipped);
- requests are spaced at least 3 seconds apart per host, with a user-agent that names the project.

`uv run python -m scripts.corpus download` implements this. Finding a model's PDF on a brand's download page (`url_kind=portal`) stays a human step: no crawling, no clicking through menus by script, no logins or forms.
**Alternatives:** Keep hand downloads (slow, error-prone). Browser automation that crawls brand portals (scraping, fragile, may break site terms).
**Consequences:** Faster, reproducible downloads with built-in checks (must be a real PDF, saved atomically, scanned afterwards). The raw files are still never committed or redistributed: they stay in gitignored `data/raw/` and the private DVC remote.
