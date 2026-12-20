#!/usr/bin/env python3
"""Scan a standalone HTML file for external CDN/font/media dependencies and file size limits.

Helps detect offline-classroom white-screen risks before embedding HTML into PPT / WPS.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

REMOTE_RE = re.compile(r"^(?:https?:)?//", re.IGNORECASE)
CSS_URL_RE = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", re.IGNORECASE)
CSS_IMPORT_RE = re.compile(r"@import\s+(?:url\(\s*)?['\"]([^'\"]+)['\"]", re.IGNORECASE)
JS_FETCH_RE = re.compile(r"\b(?:fetch|axios\.(?:get|post)|XMLHttpRequest)\b|['\"](https?://[^'\"\s]+)['\"]")


class ExternalRefParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[dict[str, str]] = []
        self._in_style = False
        self._in_script = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        attr_map = {k.lower(): (v or "").strip() for k, v in attrs}
        if tag_l == "style":
            self._in_style = True
        elif tag_l == "script":
            self._in_script = True

        for attr_name in ("src", "href", "poster", "data"):
            val = attr_map.get(attr_name, "")
            if not val:
                continue
            if tag_l == "a" and attr_name == "href":
                # Regular clickable anchor links do not break page rendering offline.
                continue
            if REMOTE_RE.match(val):
                self.refs.append({"kind": f"<{tag_l} {attr_name}>", "url": val})
            elif not val.startswith(("#", "data:", "blob:", "javascript:", "mailto:")):
                self.refs.append({"kind": f"<{tag_l} {attr_name}> (relative)", "url": val})

        inline_style = attr_map.get("style", "")
        if inline_style:
            for match in CSS_URL_RE.findall(inline_style):
                if REMOTE_RE.match(match):
                    self.refs.append({"kind": f"<{tag_l} style>", "url": match})

    def handle_endtag(self, tag: str) -> None:
        tag_l = tag.lower()
        if tag_l == "style":
            self._in_style = False
        elif tag_l == "script":
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if self._in_style:
            for match in CSS_URL_RE.findall(data):
                if REMOTE_RE.match(match):
                    self.refs.append({"kind": "<style> url()", "url": match})
            for match in CSS_IMPORT_RE.findall(data):
                if REMOTE_RE.match(match):
                    self.refs.append({"kind": "<style> @import", "url": match})
        elif self._in_script:
            for m in re.finditer(r"['\"](https?://[^'\"\s<>]+)['\"]", data):
                url = m.group(1)
                if not any(url.startswith(p) for p in ("http://www.w3.org/", "https://www.w3.org/")):
                    self.refs.append({"kind": "<script> literal", "url": url})


def inspect_html(html_path: Path, max_mib: float = 32.0) -> dict[str, Any]:
    raw = html_path.read_bytes()
    size_bytes = len(raw)
    size_mib = round(size_bytes / (1024 * 1024), 3)
    text = raw.decode("utf-8", errors="replace")

    parser = ExternalRefParser()
    parser.feed(text)

    seen: set[tuple[str, str]] = set()
    unique_refs: list[dict[str, str]] = []
    for ref in parser.refs:
        key = (ref["kind"], ref["url"])
        if key not in seen:
            seen.add(key)
            unique_refs.append(ref)

    remote_refs = [r for r in unique_refs if "(relative)" not in r["kind"]]
    relative_refs = [r for r in unique_refs if "(relative)" in r["kind"]]
    exceeds_limit = size_bytes > int(max_mib * 1024 * 1024)

    return {
        "file": str(html_path),
        "sizeBytes": size_bytes,
        "sizeMiB": size_mib,
        "maxMiB": max_mib,
        "exceedsSizeLimit": exceeds_limit,
        "remoteDependencies": remote_refs,
        "relativeDependencies": relative_refs,
        "selfContainedOfflineReady": (not remote_refs and not relative_refs and not exceeds_limit),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect a single HTML file for external CDN/font/media links and size limits."
    )
    parser.add_argument("html", type=Path, help="Path to a .html/.htm file")
    parser.add_argument(
        "--max-mib",
        type=float,
        default=32.0,
        help="Single-file size limit in MiB (default: 32.0)",
    )
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    if not args.html.is_file():
        print(f"Error: file not found: {args.html}", file=sys.stderr)
        return 2

    result = inspect_html(args.html, max_mib=args.max_mib)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"File:          {result['file']}")
        print(f"Size:          {result['sizeMiB']} MiB (limit: {result['maxMiB']} MiB) -> {'OVER LIMIT' if result['exceedsSizeLimit'] else 'OK'}")
        print(f"Remote refs:   {len(result['remoteDependencies'])}")
        for ref in result["remoteDependencies"]:
            print(f"  - [{ref['kind']}] {ref['url']}")
        print(f"Relative refs: {len(result['relativeDependencies'])}")
        for ref in result["relativeDependencies"]:
            print(f"  - [{ref['kind']}] {ref['url']}")
        print(
            "\nVerdict: "
            + ("SELF-CONTAINED (offline-ready)" if result["selfContainedOfflineReady"] else "HAS EXTERNAL/RELATIVE DEPENDENCIES OR SIZE RISK")
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
