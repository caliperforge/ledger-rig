import re
from pathlib import Path

STAGED = Path(__file__).parent.parent / "upstream/speculos"


def _staged() -> list[Path]:
    return [path for path in STAGED.rglob("*") if path.is_file()]


def test_files_lists_every_staged_file():
    body = (STAGED / "pr.md").read_text()
    files = body.split("\n## Files\n")[1].split("\n## ")[0]
    listed = set(re.findall(r"^- `([^`]+)`", files, re.MULTILINE))
    staged = {str(path.relative_to(STAGED)) for path in _staged()}
    assert listed == staged - {"pr.md", "README.md"}


def test_licence_line_is_contributed_under_speculos_licence():
    staged = [path for path in _staged() if path != STAGED / "README.md"]
    text = "\n".join(path.read_text() for path in staged)
    lines = [line for line in text.splitlines() if "licen" in line.lower()]
    assert lines == ["Contributed under the repository's licence."]
