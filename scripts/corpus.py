"""Manage the document corpus manifest (data/corpus/manifest.csv), issue #3.

Documents come from the manufacturer's own site into the manifest's local_path under
data/raw/ (gitignored, tracked by DVC in #06), either by hand or with `download`, which
fetches only the exact official PDF URLs listed in the manifest (ADR 0011: no crawling,
robots.txt respected, one request every few seconds).

Usage:
    uv run python -m scripts.corpus check [--min-docs 80]   validate manifest + licences
    uv run python -m scripts.corpus scan                    fill metadata for downloaded files
    uv run python -m scripts.corpus status                  counts per brand and doc type
    uv run python -m scripts.corpus download [--brand Hero] [--dry-run]
                                                            fetch listed direct PDF URLs, then scan

`scan` records sha256, size, page count and text density for each file it finds, marks
the row `downloaded`, and flags likely scans (little extractable text). It fails if a
PDF under data/raw/ has no manifest row, because every document must be registered
before it enters the corpus.
"""

import argparse
import csv
import hashlib
import re
import sys
import time
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import date, datetime
from enum import StrEnum
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import httpx
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, ValidationError, field_validator
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "corpus" / "manifest.csv"
REGISTER = ROOT / "docs" / "04-security-compliance" / "data-licence-register.md"
SCANNED_BELOW_CHARS_PER_PAGE = 200
USER_AGENT = (
    "RideWise-corpus/0.1 (personal learning project; "
    "+https://github.com/gvarun17/RideWise; hand-listed official PDFs only)"
)
MAX_PDF_BYTES = 100 * 1024 * 1024


class DocType(StrEnum):
    brochure = "brochure"
    owner_manual = "owner_manual"
    spec_sheet = "spec_sheet"


class Status(StrEnum):
    pending = "pending"  # listed, not downloaded yet
    downloaded = "downloaded"  # file present and scanned
    unavailable = "unavailable"  # manufacturer does not publish it (explain in notes)


class Doc(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    doc_id: str
    model_id: str
    brand: str
    doc_type: DocType
    source_url: HttpUrl
    url_kind: str = Field(pattern=r"^(direct|portal)$")
    local_path: str = Field(pattern=r"^data/raw/.+\.pdf$")
    licence_id: str = Field(pattern=r"^L\d{3}$")
    status: Status
    sha256: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    bytes: int | None = Field(default=None, gt=0)
    pages: int | None = Field(default=None, gt=0)
    chars_per_page: int | None = Field(default=None, ge=0)
    scanned: bool | None = None
    retrieved_on: date | None = None
    notes: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def empty_to_none(cls, v: object) -> object:
        return None if v == "" else v


FIELDS = list(Doc.model_fields)


def load(path: Path = MANIFEST) -> tuple[list[Doc], list[str]]:
    docs, errors = [], []
    with path.open(newline="", encoding="utf-8") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            try:
                docs.append(Doc.model_validate(row))
            except ValidationError as e:
                errors.append(f"manifest.csv:{line}: {e.errors()[0]['loc']} {e.errors()[0]['msg']}")
    return docs, errors


def save(docs: Sequence[Doc], path: Path = MANIFEST) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        for d in docs:
            row = d.model_dump(mode="json")
            row["scanned"] = "" if d.scanned is None else ("y" if d.scanned else "n")
            w.writerow({k: "" if v is None else v for k, v in row.items()})


def registered_licences(register: Path = REGISTER) -> set[str]:
    return set(re.findall(r"^\| (L\d{3}) \|", register.read_text(encoding="utf-8"), re.MULTILINE))


def check(
    docs: Sequence[Doc], root: Path = ROOT, register: Path = REGISTER, min_docs: int = 0
) -> list[str]:
    errors: list[str] = []
    licences = registered_licences(register)
    for field in ("doc_id", "local_path"):
        dupes = [k for k, n in Counter(getattr(d, field) for d in docs).items() if n > 1]
        errors += [f"duplicate {field}: {k}" for k in dupes]
    for d in docs:
        if d.licence_id not in licences:
            errors.append(f"{d.doc_id}: licence {d.licence_id} is not in the licence register")
        if d.doc_id != f"{d.model_id}--{d.doc_type.value}":
            errors.append(f"{d.doc_id}: doc_id must be <model_id>--<doc_type>")
        if d.status is Status.downloaded:
            missing = [
                f for f in ("sha256", "bytes", "pages", "retrieved_on") if getattr(d, f) is None
            ]
            if missing:
                errors.append(f"{d.doc_id}: downloaded but {missing} empty; run scan")
            elif not (root / d.local_path).is_file():
                errors.append(f"{d.doc_id}: marked downloaded but {d.local_path} is not on disk")
        if d.status is Status.unavailable and not d.notes:
            errors.append(f"{d.doc_id}: unavailable needs a note saying why")
    have = sum(d.status is Status.downloaded for d in docs)
    if have < min_docs:
        errors.append(f"{have} documents downloaded, need at least {min_docs}")
    return errors


def _pdf_stats(path: Path) -> tuple[int, int]:
    reader = PdfReader(path)
    pages = len(reader.pages)
    sample = reader.pages[: min(pages, 10)]
    chars = sum(len((p.extract_text() or "").strip()) for p in sample)
    return pages, chars // max(len(sample), 1)


def scan(docs: list[Doc], root: Path = ROOT) -> tuple[list[Doc], list[str]]:
    """Fill metadata for files on disk. Returns updated docs and problems found."""
    problems: list[str] = []
    by_path = {d.local_path: i for i, d in enumerate(docs)}
    for pdf in sorted((root / "data" / "raw").rglob("*.pdf")):
        rel = pdf.relative_to(root).as_posix()
        if rel not in by_path:
            problems.append(f"{rel}: not in manifest; add a row (with licence) before using it")
            continue
        d = docs[by_path[rel]]
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        if d.sha256 == digest and d.status is Status.downloaded:
            continue
        try:
            pages, cpp = _pdf_stats(pdf)
        except Exception as e:  # noqa: BLE001 - report any unreadable PDF and carry on
            problems.append(f"{rel}: cannot read PDF ({e})")
            continue
        mtime = datetime.fromtimestamp(pdf.stat().st_mtime).date()
        docs[by_path[rel]] = d.model_copy(
            update={
                "status": Status.downloaded,
                "sha256": digest,
                "bytes": pdf.stat().st_size,
                "pages": pages,
                "chars_per_page": cpp,
                "scanned": cpp < SCANNED_BELOW_CHARS_PER_PAGE,
                "retrieved_on": d.retrieved_on or mtime,
            }
        )
    for i, d in enumerate(docs):
        if d.status is Status.downloaded and not (root / d.local_path).is_file():
            problems.append(f"{d.local_path}: file gone; row reset to pending")
            docs[i] = d.model_copy(
                update={f: None for f in ("sha256", "bytes", "pages", "chars_per_page", "scanned")}
                | {"status": Status.pending}
            )
    return docs, problems


# ---------------------------------------------------------------- download (ADR 0011)
def _safe_url(url: str) -> str:
    """Percent-encode spaces and other unsafe characters in the path, keep the rest."""
    parts = urlsplit(url)
    return urlunsplit(parts._replace(path=quote(parts.path, safe="/%:+()'~!$&=,;@")))


class _Robots:
    """robots.txt cache per host. Fetches with the same client so TLS settings match."""

    def __init__(self, client: httpx.Client) -> None:
        self.client = client
        self.cache: dict[str, RobotFileParser | None] = {}

    def allowed(self, url: str) -> tuple[bool, str]:
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self.cache:
            self.cache[origin] = self._fetch(origin)
        rp = self.cache[origin]
        if rp is None:
            return False, f"robots.txt for {parts.netloc} could not be read; skipped to be safe"
        if not rp.can_fetch(USER_AGENT, url):
            return False, f"robots.txt on {parts.netloc} disallows this path"
        return True, ""

    def _fetch(self, origin: str) -> RobotFileParser | None:
        rp = RobotFileParser()
        try:
            r = self.client.get(f"{origin}/robots.txt")
        except httpx.HTTPError:
            return None
        if r.status_code in (401, 403):
            rp.parse(["User-agent: *", "Disallow: /"])
        elif 400 <= r.status_code < 500:
            rp.parse([])  # no robots.txt means no restrictions
        elif r.status_code >= 500:
            return None
        else:
            rp.parse(r.text.splitlines())
        return rp


def _fetch_pdf(client: httpx.Client, url: str, dest: Path) -> str | None:
    """Download url to dest atomically. Returns an error message, or None on success."""
    tmp = dest.with_suffix(".part")
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with client.stream("GET", url) as r:
            if r.status_code != 200:
                return f"HTTP {r.status_code}"
            size = 0
            with tmp.open("wb") as f:
                for block in r.iter_bytes(64 * 1024):
                    size += len(block)
                    if size > MAX_PDF_BYTES:
                        return f"larger than {MAX_PDF_BYTES // 2**20} MB; download by hand"
                    f.write(block)
        with tmp.open("rb") as f:
            if not f.read(5).startswith(b"%PDF-"):
                ctype = r.headers.get("content-type", "?")
                return f"not a PDF (content-type {ctype}); the link may need a browser"
        tmp.replace(dest)
        return None
    except httpx.HTTPError as e:
        return f"{type(e).__name__}: {e}"
    finally:
        tmp.unlink(missing_ok=True)


def download(
    docs: list[Doc],
    root: Path = ROOT,
    *,
    brand: str | None = None,
    delay_s: float = 3.0,
    dry_run: bool = False,
    force: bool = False,
    limit: int | None = None,
    client: httpx.Client | None = None,
    log: Callable[[str], None] = print,
) -> tuple[int, list[str]]:
    """Fetch pending rows that have a direct official URL. Returns (downloaded, problems)."""
    todo = [
        d
        for d in docs
        if d.url_kind == "direct"
        and d.status is not Status.unavailable
        and (force or not (root / d.local_path).is_file())
        and (brand is None or d.brand.lower() == brand.lower())
    ][:limit]
    portal = sum(1 for d in docs if d.url_kind == "portal" and not (root / d.local_path).is_file())
    log(f"{len(todo)} direct link(s) to fetch; {portal} portal row(s) still need a direct URL")
    if dry_run:
        for d in todo:
            log(f"  would fetch {d.doc_id} <- {d.source_url}")
        return 0, []

    own_client = client is None
    http = client or httpx.Client(
        headers={"User-Agent": USER_AGENT, "Accept": "application/pdf,*/*;q=0.5"},
        follow_redirects=True,
        timeout=httpx.Timeout(60.0, connect=15.0),
    )
    robots = _Robots(http)
    problems: list[str] = []
    done = 0
    last_hit: dict[str, float] = {}
    try:
        for n, d in enumerate(todo, start=1):
            url = _safe_url(str(d.source_url))
            ok, why = robots.allowed(url)
            if not ok:
                problems.append(f"{d.doc_id}: {why}")
                log(f"[{n}/{len(todo)}] skip {d.doc_id}: {why}")
                continue
            host = urlsplit(url).netloc
            wait = delay_s - (time.monotonic() - last_hit.get(host, -1e9))
            if wait > 0:
                time.sleep(wait)
            err = _fetch_pdf(http, url, root / d.local_path)
            last_hit[host] = time.monotonic()
            if err:
                problems.append(f"{d.doc_id}: {err}")
                log(f"[{n}/{len(todo)}] FAIL {d.doc_id}: {err}")
            else:
                done += 1
                log(f"[{n}/{len(todo)}] ok   {d.doc_id}")
    finally:
        if own_client:
            http.close()
    return done, problems


def status_report(docs: Sequence[Doc]) -> str:
    lines = [f"{'brand':<14}{'downloaded':>11}{'pending':>9}{'unavail.':>9}{'scanned':>9}"]
    for brand in sorted({d.brand for d in docs}):
        sub = [d for d in docs if d.brand == brand]
        c = Counter(d.status for d in sub)
        lines.append(
            f"{brand:<14}{c[Status.downloaded]:>11}{c[Status.pending]:>9}"
            f"{c[Status.unavailable]:>9}{sum(bool(d.scanned) for d in sub):>9}"
        )
    c = Counter(d.status for d in docs)
    lines.append(
        f"{'TOTAL':<14}{c[Status.downloaded]:>11}{c[Status.pending]:>9}{c[Status.unavailable]:>9}"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--min-docs", type=int, default=0)
    sub.add_parser("scan")
    sub.add_parser("status")
    dl = sub.add_parser("download", help="fetch rows with a direct official PDF URL, then scan")
    dl.add_argument("--brand", help="only this brand, e.g. Hero")
    dl.add_argument("--delay", type=float, default=3.0, help="seconds between requests per host")
    dl.add_argument("--limit", type=int, help="stop after N files")
    dl.add_argument("--force", action="store_true", help="re-download files already on disk")
    dl.add_argument("--dry-run", action="store_true", help="list what would be fetched")
    args = parser.parse_args(argv)

    docs, errors = load()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.cmd == "download":
        got, problems = download(
            docs,
            brand=args.brand,
            delay_s=args.delay,
            dry_run=args.dry_run,
            force=args.force,
            limit=args.limit,
        )
        if args.dry_run:
            return 0
        docs, scan_problems = scan(docs)
        save(docs)
        print(f"\nDownloaded {got} file(s).")
        print(status_report(docs))
        for p in problems + scan_problems:
            print(f"  ! {p}", file=sys.stderr)
        return 1 if problems or scan_problems else 0
    if args.cmd == "scan":
        docs, problems = scan(docs)
        save(docs)
        print(status_report(docs))
        for p in problems:
            print(f"  ! {p}", file=sys.stderr)
        return 1 if problems else 0
    if args.cmd == "status":
        print(status_report(docs))
        return 0
    errors = check(docs, min_docs=args.min_docs)
    for e in errors:
        print(f"  - {e}", file=sys.stderr)
    if not errors:
        print(
            f"OK: {len(docs)} documents listed, {sum(d.status is Status.downloaded for d in docs)} downloaded"
        )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
