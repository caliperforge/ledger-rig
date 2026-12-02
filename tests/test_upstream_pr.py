import re
from pathlib import Path

STAGED = Path(__file__).parent.parent / "upstream/speculos"


def _staged() -> list[Path]:
    return [path for path in STAGED.rglob("*") if path.is_file()]


def test_files_lists_every_staged_file():
    body = (STAGED / "pr.md").read_text()
    files = body.split("\n## Files\n")[1].split("\n## ")[0]
    listed = set(re.findall(r"^- `([^`]+)`", files, re.MULTILINE))
    assert listed == {str(path.relative_to(STAGED)) for path in _staged()} - {"pr.md"}


def test_licence_waits_on_the_ceo():
    text = "\n".join(path.read_text() for path in _staged())
    lines = [line for line in text.splitlines() if "licen" in line.lower()]
    assert lines
    assert all("waiting on the CEO" in line for line in lines)
