#!/usr/bin/env python3
"""PDF Reader Skill - Extract text from PDFs and save as Markdown.

Dual-engine fallback: PyPDF2 -> pdfminer.six
"""

import argparse
import sys
import os
from pathlib import Path
from datetime import datetime


def extract_with_pypdf2(pdf_path: str, max_pages: int = 0):
    """Extract text using PyPDF2. Returns (pages_list, total_page_count)."""
    from PyPDF2 import PdfReader

    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    pages_to_read = total_pages if max_pages <= 0 else min(max_pages, total_pages)

    pages = []
    for i in range(pages_to_read):
        text = reader.pages[i].extract_text() or ""
        pages.append(text)

    return pages, total_pages


def extract_with_pdfminer(pdf_path: str, max_pages: int = 0):
    """Fallback extraction using pdfminer.six."""
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTTextContainer

    pages_text = []
    page_count = 0
    for page_layout in extract_pages(pdf_path):
        page_count += 1
        if max_pages > 0 and page_count > max_pages:
            break
        text_parts = []
        for element in page_layout:
            if isinstance(element, LTTextContainer):
                text_parts.append(element.get_text())
        pages_text.append("".join(text_parts))

    return pages_text, page_count


def extract_pdf(pdf_path: str, max_pages: int = 0):
    """Extract PDF text with fallback chain."""
    try:
        pages, total = extract_with_pypdf2(pdf_path, max_pages)
        if pages and any(p.strip() for p in pages):
            return pages, total
    except Exception:
        pass

    try:
        pages, total = extract_with_pdfminer(pdf_path, max_pages)
        if pages and any(p.strip() for p in pages):
            return pages, total
    except Exception:
        pass

    return [], 0


def format_markdown(pdf_path: str, pages: list, total_pages: int) -> str:
    """Format extracted text as Markdown."""
    filename = Path(pdf_path).name
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        f"# {filename}",
        "",
        "## 元数据",
        f"- 源文件: {pdf_path}",
        f"- 页数: {total_pages}",
        f"- 提取时间: {timestamp}",
        "",
        "## 正文",
        "",
    ]

    for i, page_text in enumerate(pages):
        if i > 0:
            lines.append("")
            lines.append("--- PAGE BREAK ---")
            lines.append("")
        cleaned = page_text.strip()
        if cleaned:
            lines.append(cleaned)
        else:
            lines.append(f"[第 {i+1} 页: 无法提取文本]")

    return "\n".join(lines)


def process_single_pdf(pdf_path: str, output_path: str,
                       fmt: str = "md", max_pages: int = 0) -> bool:
    """Process a single PDF file."""
    pages, total = extract_pdf(pdf_path, max_pages)

    if total == 0:
        print(f"[ERROR] 无法提取: {pdf_path}", file=sys.stderr)
        return False

    if fmt == "md":
        content = format_markdown(pdf_path, pages, total)
    else:
        content = "\n\n--- PAGE BREAK ---\n\n".join(p.strip() for p in pages)

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"[OK] {pdf_path} -> {output_path} ({total} pages, {len(content)} chars)")
    return True


def main():
    parser = argparse.ArgumentParser(description="PDF text extraction")
    parser.add_argument("--input", required=True, help="PDF file or directory")
    parser.add_argument("--output", required=True, help="Output file or directory")
    parser.add_argument("--format", default="md", choices=["md", "txt"],
                        help="Output format (default: md)")
    parser.add_argument("--max-pages", type=int, default=0,
                        help="Max pages per PDF (0=all)")
    parser.add_argument("--encoding", default="utf-8",
                        help="Output encoding (default: utf-8)")

    args = parser.parse_args()
    input_path = Path(args.input)

    if input_path.is_file():
        ok = process_single_pdf(str(input_path), args.output, args.format,
                                args.max_pages)
        return 0 if ok else 1

    elif input_path.is_dir():
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)

        pdfs = sorted(input_path.glob("*.pdf"))
        if not pdfs:
            print(f"[WARNING] 目录中未找到 PDF: {input_path}", file=sys.stderr)
            return 1

        success = 0
        for pdf in pdfs:
            out_name = pdf.stem + "_extracted." + args.format
            out_path = output_dir / out_name
            if process_single_pdf(str(pdf), str(out_path), args.format,
                                  args.max_pages):
                success += 1

        print(f"\n完成: {success}/{len(pdfs)} 个 PDF 提取成功")
        return 0 if success == len(pdfs) else 1

    else:
        print(f"[ERROR] 路径不存在: {input_path}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
