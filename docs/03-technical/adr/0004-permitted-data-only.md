# ADR 0004: Permitted data only; raw files outside Git
**Status:** Accepted; the "download by hand" part is superseded by [ADR 0011](0011-scripted-download-of-listed-pdfs.md)
**Context:** Brochures, manuals and reviews are copyrighted; site terms may forbid scraping. The repo is public.
**Decision:** Use only documents that manufacturers or governments publish for download, used for personal learning, each recorded in the [licence register](../../04-security-compliance/data-licence-register.md). No automated scraping. Raw files live in a private DVC remote, never in the public repo. Reviews are written by me or synthetic. Dealer data is synthetic.
**Alternatives:** Scrape portals (terms risk, unstable); commit PDFs to Git (redistribution risk, repo bloat).
**Consequences:** Smaller corpus but legally clean. Public repo contains code, docs, eval questions and small synthetic samples only.
