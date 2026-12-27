"""PDF -> cleaned, section-aware, de-duplicated chunks."""
import re
from pathlib import Path
import pymupdf

DATA = Path(__file__).resolve().parents[1] / "data"
CATEGORY = ["Fixed Deposits", "Payments & UPI", "Credit Cards", "Savings Accounts", "Personal Loans", "KYC & Security"]
HEADING = re.compile(r"^(Section \d+(\.\d+)?:|\d+\.\d+ [A-Z]|Q\d{3}:)")


def clean(line: str) -> str:
    line = re.sub(r"(?<![A-Za-z0-9])I(?=\d)", "₹", line.replace("■", "₹").replace("**", ""))
    return re.sub(r"\s+", " ", line).strip()


def fingerprint(text: str) -> str:
    """Ignore numbering that differs between copies; keep every amount and condition."""
    text = re.sub(r"Q\d{3}:|\([^)]*case \d+\)|\[Reference[^\]]*\]|tier code \w+-\d+|(Rule|Protocol) \d+\.\d+", "", text)
    return re.sub(r"\W+", "", text.lower())


def load_chunks(size: int = 900) -> list[dict]:
    chunks, seen = [], set()
    for i, category in enumerate(CATEGORY, 1):
        name, section, buf, page = f"sample_{i}.pdf", "Overview", [], 1

        def flush():
            text = "\n".join(buf)
            buf.clear()
            key = (name, fingerprint(text))
            if len(text) > 40 and "](#" not in text and key not in seen:
                seen.add(key)
                chunks.append({"id": f"{i}-{len(chunks)}", "text": text, "source": name,
                               "category": category, "section": section, "page": page})

        with pymupdf.open(DATA / name) as doc:
            for number, pdf_page in enumerate(doc, 1):
                for line in map(clean, pdf_page.get_text().splitlines()):
                    if not line:
                        continue
                    heading = HEADING.match(line)
                    if heading or sum(map(len, buf)) + len(line) > size:
                        flush()
                    if heading:
                        # FAQ entries stay attached to the FAQ section they sit in.
                        if line.startswith("Q"):
                            section = section.split(" / ")[0] + " / " + line[:4]
                        else:
                            section = line[:90]
                    if not buf:
                        page = number
                    buf.append(line)
        flush()
    return chunks
