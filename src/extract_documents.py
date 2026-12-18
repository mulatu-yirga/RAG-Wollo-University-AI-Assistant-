from pathlib import Path

from pypdf import PdfReader
from docx import Document

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def extract_pdf(path: Path) -> str:
    reader = PdfReader(path)
    pages = []

    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"\n\n[Page {number}]\n{text}")

    return "".join(pages)


def extract_docx(path: Path) -> str:
    document = Document(path)
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    return "\n".join(p for p in paragraphs if p.strip())


def extract_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def main():
    supported = [".pdf", ".docx", ".txt"]
    processed_count = 0

    for file in RAW_DIR.iterdir():
        if not file.is_file():
            continue

        suffix = file.suffix.lower()

        if suffix not in supported:
            continue

        if suffix == ".pdf":
            text = extract_pdf(file)
        elif suffix == ".docx":
            text = extract_docx(file)
        else:
            text = extract_txt(file)

        output_file = PROCESSED_DIR / f"{file.stem}.txt"
        output_file.write_text(text, encoding="utf-8")

        processed_count += 1
        print(f"Extracted: {file.name} -> {output_file.name}")

    print(f"\nCompleted. Processed {processed_count} files.")


if __name__ == "__main__":
    main()