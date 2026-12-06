import shutil
from pathlib import Path

import pytest
from reportlab.pdfgen import canvas

from scripts.corpus import MANIFEST, REGISTER, Status, check, load, save, scan


def _pdf(path: Path, text: str, pages: int = 2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), invariant=True)
    for i in range(pages):
        y = 800
        for _ in range(30):
            c.drawString(
                40, y, f"{text} page {i + 1} - tyre pressure 25 psi, service every 3000 km"
            )
            y -= 20
        c.showPage()
    c.save()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "data" / "corpus").mkdir(parents=True)
    shutil.copy(MANIFEST, tmp_path / "data" / "corpus" / "manifest.csv")
    return tmp_path


def test_committed_manifest_is_valid() -> None:
    docs, errors = load()
    assert errors == []
    assert len(docs) >= 80
    assert len({d.model_id for d in docs}) == 40
    assert check(docs) == []


def test_every_licence_is_registered() -> None:
    docs, _ = load()
    text = REGISTER.read_text()
    for lic in {d.licence_id for d in docs}:
        assert f"| {lic} |" in text


def test_scan_fills_metadata(repo: Path) -> None:
    docs, _ = load(repo / "data" / "corpus" / "manifest.csv")
    target = docs[0]
    _pdf(repo / target.local_path, "Shine 125 owner's manual")

    docs, problems = scan(docs, root=repo)
    assert problems == []
    d = docs[0]
    assert d.status is Status.downloaded
    assert d.pages == 2 and d.sha256 and d.bytes and d.retrieved_on
    assert d.scanned is False
    assert check(docs, root=repo) == []


def test_scan_flags_unregistered_files(repo: Path) -> None:
    docs, _ = load(repo / "data" / "corpus" / "manifest.csv")
    _pdf(repo / "data" / "raw" / "honda" / "random.pdf", "unknown")
    _, problems = scan(docs, root=repo)
    assert problems == [
        "data/raw/honda/random.pdf: not in manifest; add a row (with licence) before using it"
    ]


def test_image_only_pdf_marked_scanned(repo: Path) -> None:
    docs, _ = load(repo / "data" / "corpus" / "manifest.csv")
    path = repo / docs[1].local_path
    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), invariant=True)
    c.rect(50, 50, 400, 600, fill=1)  # no text at all
    c.showPage()
    c.save()
    docs, _ = scan(docs, root=repo)
    assert docs[1].scanned is True


def test_deleted_file_resets_row(repo: Path) -> None:
    manifest = repo / "data" / "corpus" / "manifest.csv"
    docs, _ = load(manifest)
    _pdf(repo / docs[0].local_path, "x")
    docs, _ = scan(docs, root=repo)
    save(docs, manifest)
    (repo / docs[0].local_path).unlink()
    docs, problems = scan(load(manifest)[0], root=repo)
    assert docs[0].status is Status.pending and docs[0].sha256 is None
    assert problems and "file gone" in problems[0]


def test_min_docs_gate() -> None:
    docs, _ = load()
    errors = check(docs, min_docs=80)
    assert errors and "need at least 80" in errors[-1]
