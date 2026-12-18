#!/usr/bin/env python3
"""Audit basic accessibility requirements in the site's static HTML pages."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path


@dataclass(frozen=True)
class AccessibilityIssue:
    page: str
    line: int
    message: str


class AccessibilityParser(HTMLParser):
    VOID_ELEMENTS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_text: list[str] = []
        self.in_title = False
        self.label_depth = 0
        self.labelled_ids: set[str] = set()
        self.controls: list[tuple[int, str, dict[str, str], bool]] = []
        self.images: list[tuple[int, dict[str, str]]] = []
        self.h1_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._start(tag, attrs)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._start(tag, attrs)

    def _start(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        name = tag.lower()
        values = {key.lower(): value or "" for key, value in attrs}
        line = self.getpos()[0]
        if name == "title":
            self.in_title = True
        elif name == "label":
            self.label_depth += 1
            if values.get("for"):
                self.labelled_ids.add(values["for"])
        elif name in {"input", "select", "textarea"}:
            self.controls.append((line, name, values, self.label_depth > 0))
        elif name == "img":
            self.images.append((line, values))
        elif name == "h1":
            self.h1_count += 1

        if name not in self.VOID_ELEMENTS and name != "label" and name != "title":
            return

    def handle_endtag(self, tag: str) -> None:
        name = tag.lower()
        if name == "label" and self.label_depth:
            self.label_depth -= 1
        elif name == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text.append(data)


def audit_site(site_root: Path) -> tuple[int, list[AccessibilityIssue]]:
    root = site_root.resolve()
    pages = sorted(
        path for path in root.rglob("*.html")
        if not any(part.startswith(".") for part in path.relative_to(root).parts)
    )
    issues: list[AccessibilityIssue] = []

    for page in pages:
        relative = page.relative_to(root).as_posix()
        parser = AccessibilityParser()
        try:
            parser.feed(page.read_text(encoding="utf-8"))
            parser.close()
        except (OSError, UnicodeError) as exc:
            issues.append(AccessibilityIssue(relative, 1, f"cannot read HTML: {exc}"))
            continue

        if not "".join(parser.title_text).strip():
            issues.append(AccessibilityIssue(relative, 1, "missing or empty document <title>"))

        if parser.h1_count == 0:
            issues.append(AccessibilityIssue(relative, 1, "missing page-level <h1>"))

        for line, attrs in parser.images:
            if "alt" not in attrs:
                issues.append(AccessibilityIssue(relative, line, "image is missing an alt attribute"))

        for line, tag, attrs, wrapped_by_label in parser.controls:
            input_type = attrs.get("type", "").lower()
            if tag == "input" and input_type == "hidden":
                continue
            if tag == "input" and input_type in {"submit", "reset", "button"} and attrs.get("value", "").strip():
                continue
            has_name = (
                bool(attrs.get("aria-label", "").strip())
                or bool(attrs.get("aria-labelledby", "").strip())
                or wrapped_by_label
                or (bool(attrs.get("id")) and attrs["id"] in parser.labelled_ids)
            )
            if not has_name:
                issues.append(
                    AccessibilityIssue(relative, line, f"<{tag}> has no associated label or accessible name")
                )

    return len(pages), issues


def main() -> int:
    cli = argparse.ArgumentParser(description="Audit basic accessibility in static HTML pages.")
    cli.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="site root (defaults to repository root)",
    )
    args = cli.parse_args()

    page_count, issues = audit_site(args.root)
    print(f"Audited {page_count} HTML pages for titles, H1 headings, image alt text, and form labels.")
    if issues:
        for issue in issues:
            print(f"{issue.page}:{issue.line}: {issue.message}")
        print(f"FAILED: {len(issues)} accessibility issue(s).")
        return 1

    print("PASS: no issues found by the basic static accessibility audit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
