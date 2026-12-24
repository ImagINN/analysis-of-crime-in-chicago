"""Build the report PDF from docs/report/report.md (run from the project root).

Counts the words of the main text (Introduction to Conclusion, excluding captions,
tables, references and appendices), writes it into the cover, converts the
Markdown to HTML with pandoc and prints the HTML to PDF with headless Chrome.
Student name and ID are read from docs/report/student.json
({"name": "...", "id": "..."}), which is not tracked by git.
Requires pandoc and Google Chrome/Chromium (path via CHROME env var).
"""
import json
import os
import re
import subprocess
from pathlib import Path

REPORT_DIR = Path("docs") / "report"
SRC = REPORT_DIR / "report.md"
HTML = REPORT_DIR / "report.html"
PDF = REPORT_DIR / "report.pdf"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def count_words(md: str) -> int:
    body = md.split("# 1. Introduction", 1)[1].split("# References", 1)[0]
    keep = [l for l in body.splitlines()
            if not l.startswith(("*Figure", "|", "![", "**Table"))]
    text = re.sub(r"\$[^$]*\$", " x ", " ".join(keep))
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%–−+/-]*", text))


def main() -> None:
    md = SRC.read_text(encoding="utf-8")
    n = count_words(md)
    tmp = REPORT_DIR / "_build.md"
    md = md.replace("[WORD_COUNT]", f"{n:,}")
    # Student details are kept in an untracked local file (docs/report/student.json),
    # so they are not published with the repository.
    info_file = REPORT_DIR / "student.json"
    if info_file.exists():
        info = json.loads(info_file.read_text(encoding="utf-8"))
        md = md.replace("[STUDENT_NAME]", info["name"]).replace("[STUDENT_ID]", info["id"])
    # Optional section from an untracked local file (docs/report/ai_statement.md).
    statement = REPORT_DIR / "ai_statement.md"
    md = md.replace("[AI_STATEMENT]", statement.read_text(encoding="utf-8").strip() if statement.exists() else "")
    # Wrap figure captions (lines starting with *Figure) in a styled block.
    md = re.sub(r"^(\*Figure .+\*)$", r"::: caption\n\1\n:::", md, flags=re.M)
    tmp.write_text(md, encoding="utf-8")
    subprocess.run(["pandoc", str(tmp.name), "-s", "--mathml", "--css", "report.css",
                    "--metadata", "lang=en", "-o", HTML.name], cwd=REPORT_DIR, check=True)
    tmp.unlink()
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF.resolve()}", HTML.resolve().as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Main-text words: {n:,}  ->  {PDF}")


if __name__ == "__main__":
    main()
