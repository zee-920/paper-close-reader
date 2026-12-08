#!/usr/bin/env python3
"""Build an offline HTML reader from editable close-reading notes."""

import argparse
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import quote, urlsplit


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "reader.html"


def text_field(data, name, *, required=False):
    value = data.get(name, "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"{name} must be {'non-empty ' if required else ''}text")
    return value.strip()


def https_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None:
        raise ValueError("Online sources must use HTTPS without embedded credentials")
    return value


def pdf_url(value, output_dir):
    if urlsplit(value).scheme:
        return https_url(value)
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value or path.suffix.lower() != ".pdf":
        raise ValueError("Use a PDF path within the HTML output directory")
    file = (output_dir / path).resolve()
    if not file.is_relative_to(output_dir) or not file.is_file():
        raise ValueError(f"Missing local PDF next to the reader: {value}")
    with file.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError(f"Local file does not have a PDF header: {value}")
    return "./" + quote(path.as_posix())


def build_card(card, page_count):
    required = ("category", "title", "locator", "reading_label", "reading")
    result = {key: text_field(card, key, required=True) for key in required}
    result.update({key: text_field(card, key) for key in ("excerpt", "annotation")})
    page = card.get("page")
    if page is not None and (type(page) is not int or page_count is None or not 1 <= page <= page_count):
        raise ValueError(f"Unverified PDF page {page!r} for card {result['title']!r}")
    result["page"] = page
    return result


def build_paper(paper, output_dir):
    result = {key: text_field(paper, key, required=True) for key in ("id", "title", "coverage")}
    if not re.fullmatch(r"[a-z][a-z0-9-]*", result["id"]):
        raise ValueError(f"Invalid paper id: {result['id']!r}")
    result["version"] = text_field(paper, "version")
    source = text_field(paper, "source")
    pdf = text_field(paper, "pdf")
    result["source"] = https_url(source) if source else ""
    result["pdf"] = pdf_url(pdf, output_dir) if pdf else ""
    page_count = paper.get("page_count")
    if page_count is not None and (not pdf or type(page_count) is not int or page_count < 1):
        raise ValueError("A positive page_count requires a PDF")
    result["page_count"] = page_count
    if not isinstance(paper.get("cards"), list):
        raise ValueError("cards must be an array")
    result["cards"] = [build_card(card, page_count) for card in paper["cards"]]
    return result


def render(data, output_dir):
    if not isinstance(data.get("papers"), list) or not data["papers"]:
        raise ValueError("Supply at least one paper")
    title = text_field(data, "title", required=True)
    papers = [build_paper(paper, output_dir) for paper in data["papers"]]
    if len({paper["id"] for paper in papers}) != len(papers):
        raise ValueError("Paper ids must be unique")
    # Keep manuscript text inside its JSON script element, even if it contains HTML.
    embedded = json.dumps({"title": title, "papers": papers}, ensure_ascii=False)
    embedded = embedded.replace("<", "\\u003c")
    return TEMPLATE.read_text(encoding="utf-8").replace("__READER_DATA__", embedded, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == args.notes.resolve() or output.suffix.lower() != ".html":
        parser.error("Use a separate .html output path")
    try:
        data = json.loads(args.notes.read_text(encoding="utf-8-sig"))
        html = render(data, output.parent)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(html, encoding="utf-8")
    except (AttributeError, OSError, TypeError, ValueError) as error:
        parser.exit(1, f"Reader build failed: {error}\n")
    print(f"Built {output}")


if __name__ == "__main__":
    main()
