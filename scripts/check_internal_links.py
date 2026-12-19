#!/usr/bin/env python3
"""Check local HTML references and in-page fragment targets.

External URLs are intentionally not fetched. Root-relative URLs resolve from the
repository root; ordinary relative URLs resolve from the referring HTML file.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK_ATTRIBUTES = {"href", "src", "data"}


class ReferenceParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.references: list[tuple[int, str]] = []
        self.anchors: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            name = name.lower()
            if name in LINK_ATTRIBUTES and value:
                self.references.append((self.getpos()[0], value.strip()))
            if name == "id" and value:
                self.anchors.add(value)
            if tag.lower() == "a" and name == "name" and value:
                self.anchors.add(value)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


@dataclass(frozen=True)
class LinkIssue:
    source: str
    line: int
    target: str
    reason: str


def _inside(root: Path, candidate: Path) -> bool:
    try:
        candidate.relative_to(root)
        return True
    except ValueError:
        return False


def check_site(site_root: Path) -> tuple[int, int, list[LinkIssue]]:
    root = site_root.resolve()
    pages = sorted(
        path for path in root.rglob("*.html")
        if not any(part.startswith(".") for part in path.relative_to(root).parts)
    )
    issues: list[LinkIssue] = []
    checked = 0
    anchor_cache: dict[Path, set[str]] = {}

    def anchors_for(path: Path) -> set[str]:
        if path not in anchor_cache:
            parser = ReferenceParser()
            parser.feed(path.read_text(encoding="utf-8"))
            parser.close()
            anchor_cache[path] = parser.anchors
        return anchor_cache[path]

    for page in pages:
        parser = ReferenceParser()
        try:
            parser.feed(page.read_text(encoding="utf-8"))
            parser.close()
        except (OSError, UnicodeError) as exc:
            issues.append(LinkIssue(page.relative_to(root).as_posix(), 1, "", f"cannot read HTML: {exc}"))
            continue

        for line, raw_url in parser.references:
            parsed = urlsplit(raw_url)
            if parsed.scheme or parsed.netloc:
                continue

            checked += 1
            url_path = unquote(parsed.path)
            if not url_path:
                candidate = page
            elif url_path.startswith("/"):
                candidate = root / url_path.lstrip("/")
            else:
                candidate = page.parent / url_path

            candidate = candidate.resolve()
            source_name = page.relative_to(root).as_posix()
            if not _inside(root, candidate):
                issues.append(LinkIssue(source_name, line, raw_url, "path escapes the site root"))
                continue

            if candidate.is_dir():
                candidate = candidate / "index.html"

            if not candidate.is_file():
                issues.append(LinkIssue(source_name, line, raw_url, "target file does not exist"))
                continue

            fragment = unquote(parsed.fragment)
            if fragment and candidate.suffix.lower() in {".html", ".htm"}:
                try:
                    target_anchors = anchors_for(candidate)
                except (OSError, UnicodeError) as exc:
                    issues.append(LinkIssue(source_name, line, raw_url, f"cannot read fragment target: {exc}"))
                    continue
                if fragment not in target_anchors:
                    issues.append(LinkIssue(source_name, line, raw_url, "fragment target does not exist"))

    return len(pages), checked, issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Check local links and fragments in the static HTML site.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="site root (defaults to the repository root)",
    )
    args = parser.parse_args()

    pages, checked, issues = check_site(args.root)
    print(f"Checked {checked} local references across {pages} HTML pages.")
    if issues:
        for issue in issues:
            print(f"{issue.source}:{issue.line}: {issue.target!r}: {issue.reason}.")
        print(f"FAILED: {len(issues)} broken local reference(s).")
        return 1

    print("PASS: all local HTML references and fragments resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
