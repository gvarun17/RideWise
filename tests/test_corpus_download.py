import io
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx
import pytest
from reportlab.pdfgen import canvas

from scripts.corpus import USER_AGENT, Doc, Status, _safe_url, download, load, scan


def _pdf_bytes() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, invariant=True)
    for i in range(2):
        c.drawString(40, 800, f"Owner's manual page {i + 1}: tyre pressure 25 psi " * 4)
        c.showPage()
    c.save()
    return buf.getvalue()


PDF = _pdf_bytes()
SEEN_AGENTS: list[str] = []
HITS: list[tuple[str, float]] = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:  # keep test output quiet
        pass

    def do_GET(self) -> None:
        SEEN_AGENTS.append(self.headers.get("User-Agent", ""))
        HITS.append((self.path, time.monotonic()))
        routes: dict[str, tuple[int, str, bytes]] = {
            "/robots.txt": (200, "text/plain", b"User-agent: *\nDisallow: /private/\n"),
            "/docs/a.pdf": (200, "application/pdf", PDF),
            "/docs/b.pdf": (200, "application/pdf", PDF),
            "/docs/with%20space.pdf": (200, "application/pdf", PDF),
            "/docs/page.pdf": (200, "text/html", b"<html>Please enable JavaScript</html>"),
            "/private/c.pdf": (200, "application/pdf", PDF),
        }
        status, ctype, body = routes.get(self.path, (404, "text/plain", b"not found"))
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture(scope="module")
def server() -> Iterator[str]:
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def _docs(base: str, paths: list[str]) -> list[Doc]:
    real, _ = load()
    out = []
    for d, path in zip(real, paths, strict=False):
        out.append(
            Doc.model_validate({**d.model_dump(), "source_url": base + path, "url_kind": "direct"})
        )
    # one portal row that must be ignored
    out.append(Doc.model_validate({**real[len(paths)].model_dump(), "url_kind": "portal"}))
    return out


@pytest.fixture
def client() -> Iterator[httpx.Client]:
    with httpx.Client(
        headers={"User-Agent": USER_AGENT}, follow_redirects=True, trust_env=False
    ) as c:
        yield c


def test_downloads_valid_pdfs_and_reports_problems(
    server: str, tmp_path: Path, client: httpx.Client
) -> None:
    docs = _docs(server, ["/docs/a.pdf", "/docs/page.pdf", "/docs/missing.pdf", "/private/c.pdf"])
    got, problems = download(docs, tmp_path, delay_s=0, client=client, log=lambda _: None)

    assert got == 1
    assert (tmp_path / docs[0].local_path).read_bytes() == PDF
    assert len(problems) == 3
    assert "not a PDF" in problems[0]
    assert "HTTP 404" in problems[1]
    assert "robots.txt" in problems[2] and "disallows" in problems[2]
    # failed downloads leave nothing behind (no partial or HTML files)
    for d in docs[1:]:
        assert not (tmp_path / d.local_path).exists()
        assert not (tmp_path / d.local_path).with_suffix(".part").exists()


def test_downloaded_files_scan_cleanly(server: str, tmp_path: Path, client: httpx.Client) -> None:
    docs = _docs(server, ["/docs/a.pdf", "/docs/b.pdf"])
    download(docs, tmp_path, delay_s=0, client=client, log=lambda _: None)
    docs, problems = scan(docs, root=tmp_path)
    assert problems == []
    assert [d.status for d in docs[:2]] == [Status.downloaded, Status.downloaded]
    assert docs[2].status is Status.pending  # portal row untouched


def test_skips_existing_files_unless_forced(
    server: str, tmp_path: Path, client: httpx.Client
) -> None:
    docs = _docs(server, ["/docs/a.pdf"])
    assert download(docs, tmp_path, delay_s=0, client=client, log=lambda _: None)[0] == 1
    assert download(docs, tmp_path, delay_s=0, client=client, log=lambda _: None)[0] == 0
    assert (
        download(docs, tmp_path, delay_s=0, force=True, client=client, log=lambda _: None)[0] == 1
    )


def test_dry_run_fetches_nothing(server: str, tmp_path: Path) -> None:
    lines: list[str] = []
    docs = _docs(server, ["/docs/a.pdf", "/docs/b.pdf"])
    got, problems = download(docs, tmp_path, dry_run=True, log=lines.append)
    assert (got, problems) == (0, [])
    assert "2 direct link(s) to fetch; 1 portal row(s)" in lines[0]
    assert not any(tmp_path.rglob("*.pdf"))


def test_waits_between_requests_to_same_host(
    server: str, tmp_path: Path, client: httpx.Client
) -> None:
    HITS.clear()
    docs = _docs(server, ["/docs/a.pdf", "/docs/b.pdf"])
    download(docs, tmp_path, delay_s=0.5, client=client, log=lambda _: None)
    pdf_hits = [t for path, t in HITS if path.endswith(".pdf")]
    assert len(pdf_hits) == 2 and pdf_hits[1] - pdf_hits[0] >= 0.45


def test_identifies_itself(server: str, tmp_path: Path, client: httpx.Client) -> None:
    SEEN_AGENTS.clear()
    download(_docs(server, ["/docs/a.pdf"]), tmp_path, delay_s=0, client=client, log=lambda _: None)
    assert SEEN_AGENTS and all(a.startswith("RideWise-corpus/") for a in SEEN_AGENTS)


def test_brand_filter_and_limit(server: str, tmp_path: Path, client: httpx.Client) -> None:
    docs = _docs(server, ["/docs/a.pdf", "/docs/b.pdf"])
    assert download(docs, tmp_path, delay_s=0, limit=1, client=client, log=lambda _: None)[0] == 1
    other = download(
        docs, tmp_path, brand="NoSuchBrand", delay_s=0, client=client, log=lambda _: None
    )
    assert other == (0, [])


def test_safe_url_encodes_spaces_only() -> None:
    url = "https://x.com/a/Splendor+_FI_(May_2022) final.pdf"
    assert _safe_url(url) == "https://x.com/a/Splendor+_FI_(May_2022)%20final.pdf"
    assert _safe_url("https://x.com/a/Xpulse%20200.pdf") == "https://x.com/a/Xpulse%20200.pdf"


def test_spaces_in_url_are_fetched(server: str, tmp_path: Path, client: httpx.Client) -> None:
    docs = _docs(server, ["/docs/with space.pdf"])
    assert download(docs, tmp_path, delay_s=0, client=client, log=lambda _: None)[0] == 1
