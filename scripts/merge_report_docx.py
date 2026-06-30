"""Merge rewritten text into source docx, preserving images and figure captions."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = Path(r"C:\Users\alexa\Downloads")
TARGET = ROOT / "docs" / "Otchet_pererabotannyy.docx"
DOWNLOADS_TARGET = DOWNLOADS / "Otchet_fitnes_pererabotannyy.docx"
REWRITTEN = ROOT / "docs" / "OTCHET_pererabotannyy.txt"

FIGURE_PATTERN = re.compile(r"^Рисунок\s+\d+", re.IGNORECASE)
TABLE_PATTERN = re.compile(r"^Таблица\s+\d+", re.IGNORECASE)
SKIP_PATTERNS = (
    re.compile(r"^ПРИЛОЖЕНИЕ", re.IGNORECASE),
    re.compile(r"^using\s+", re.IGNORECASE),
    re.compile(r"^namespace\s+", re.IGNORECASE),
    re.compile(r"^\s*\{"),
    re.compile(r"^\s*\}"),
    re.compile(r"^public\s+class", re.IGNORECASE),
    re.compile(r"^private\s+", re.IGNORECASE),
)


def find_source_docx() -> Path:
    candidates = [
        p
        for p in DOWNLOADS.glob("*.docx")
        if not p.name.startswith("~$")
    ]
    preferred = DOWNLOADS / "ццц.docx"
    if preferred.exists():
        return preferred
    if not candidates:
        raise FileNotFoundError("No docx in Downloads")
    return max(candidates, key=lambda p: p.stat().st_mtime)


def load_rewritten_paragraphs() -> list[str]:
    text = REWRITTEN.read_text(encoding="utf-8")
    paragraphs: list[str] = []
    for block in text.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) == 1:
            paragraphs.append(lines[0])
        else:
            header = lines[0]
            if header.isupper() or re.match(r"^\d", header) or header.endswith(":"):
                paragraphs.append(header)
                body = " ".join(lines[1:])
                if body:
                    paragraphs.append(body)
            else:
                paragraphs.append(" ".join(lines))
    return paragraphs


def should_skip_paragraph(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return True
    if FIGURE_PATTERN.match(stripped):
        return True
    if TABLE_PATTERN.match(stripped):
        return True
    for pattern in SKIP_PATTERNS:
        if pattern.match(stripped):
            return True
    if stripped.startswith("Негосударственное") or stripped.startswith("ОТЧЕТ"):
        return True
    if stripped.startswith("СОДЕРЖАНИЕ"):
        return True
    return False


def is_replaceable(text: str) -> bool:
    stripped = text.strip()
    if not stripped or len(stripped) < 20:
        return False
    if should_skip_paragraph(stripped):
        return False
    if stripped.isupper() and len(stripped) < 80:
        return False
    return True


def set_paragraph_text(paragraph, replacement: str) -> None:
    """Replace paragraph text without breaking Unicode."""
    for run in paragraph.runs:
        run.text = ""
    if paragraph.runs:
        paragraph.runs[0].text = replacement
    else:
        paragraph.add_run(replacement)


def main() -> None:
    source_path = find_source_docx()
    shutil.copy2(source_path, TARGET)
    doc = Document(TARGET)

    new_paragraphs = load_rewritten_paragraphs()
    new_index = 0

    for paragraph in doc.paragraphs:
        if not is_replaceable(paragraph.text):
            continue
        if new_index >= len(new_paragraphs):
            break
        set_paragraph_text(paragraph, new_paragraphs[new_index])
        new_index += 1

    doc.save(TARGET)
    shutil.copy2(TARGET, DOWNLOADS_TARGET)
    print(f"Source: {source_path}")
    print(f"Saved: {TARGET}")
    print(f"Downloads copy: {DOWNLOADS_TARGET}")
    print(f"Replaced paragraphs: {new_index}/{len(new_paragraphs)}")


if __name__ == "__main__":
    main()
