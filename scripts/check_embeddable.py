#!/usr/bin/env python3
"""Check whether a URL's HTTP headers allow inline iframe embedding in PPT / WPS.

Inspects HTTPS scheme, X-Frame-Options, and CSP frame-ancestors using Python 3 stdlib.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def parse_frame_ancestors(csp_values: list[str]) -> list[str]:
    directives: list[str] = []
    for csp in csp_values:
        for part in csp.split(";"):
            part = part.strip()
            if part.lower().startswith("frame-ancestors"):
                tokens = part.split()[1:]
                directives.extend(tokens)
    return directives


def check_url(url: str, timeout: float = 10.0) -> dict[str, Any]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Unsupported URL (expected http/https): {url}")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; InteractivePPTGuide-EmbedCheck/1.0)",
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        },
        method="GET",
    )

    status = None
    final_url = url
    xfo_values: list[str] = []
    csp_values: list[str] = []
    error_msg = None

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            final_url = resp.geturl()
            xfo_values = resp.headers.get_all("X-Frame-Options") or []
            csp_values = resp.headers.get_all("Content-Security-Policy") or []
    except urllib.error.HTTPError as err:
        status = err.code
        final_url = err.geturl()
        if err.headers:
            xfo_values = err.headers.get_all("X-Frame-Options") or []
            csp_values = err.headers.get_all("Content-Security-Policy") or []
        error_msg = f"HTTP {err.code}"
    except Exception as err:
        return {
            "url": url,
            "reachable": False,
            "error": str(err),
            "wpsInlineLikely": False,
            "powerpointInlineLikely": False,
            "reasons": [f"Request failed: {err}"],
        }

    final_parsed = urllib.parse.urlparse(final_url)
    is_https = final_parsed.scheme == "https"
    xfo_norm = [v.strip().upper() for v in xfo_values]
    frame_ancestors = parse_frame_ancestors(csp_values)

    reasons: list[str] = []
    blocked_by_header = False

    for val in xfo_norm:
        if val.startswith("DENY") or val.startswith("SAMEORIGIN"):
            blocked_by_header = True
            reasons.append(f"X-Frame-Options: {val} blocks cross-origin iframe embedding")

    if frame_ancestors:
        lowered = [t.lower() for t in frame_ancestors]
        if "'none'" in lowered or "'self'" in lowered:
            if "*" not in lowered:
                blocked_by_header = True
                reasons.append(f"CSP frame-ancestors ({' '.join(frame_ancestors)}) restricts iframe embedding")
        elif "*" not in lowered and not any(re.match(r"^https?:$", t) for t in lowered):
            blocked_by_header = True
            reasons.append(f"CSP frame-ancestors only allows specific origins: {' '.join(frame_ancestors)}")

    if not is_https:
        reasons.append("Final URL is not HTTPS (Windows PowerPoint ContentApp inline mode requires HTTPS)")

    if status and status >= 400:
        reasons.append(f"HTTP status {status} returned (page may require login or restrict automated access)")

    wps_ok = (status is not None and status < 400) and not blocked_by_header
    ppt_ok = wps_ok and is_https

    if not reasons:
        reasons.append("No X-Frame-Options or restrictive CSP frame-ancestors header detected")

    return {
        "url": url,
        "finalUrl": final_url,
        "reachable": True,
        "httpStatus": status,
        "https": is_https,
        "xFrameOptions": xfo_values,
        "cspFrameAncestors": frame_ancestors,
        "wpsInlineLikely": wps_ok,
        "powerpointInlineLikely": ppt_ok,
        "error": error_msg,
        "reasons": reasons,
        "note": "Header pre-check only; login walls, JS frame-busters, or local network firewalls must still be tested on the presentation machine.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check if a web page's headers permit inline embedding in WPS / PowerPoint."
    )
    parser.add_argument("url", help="Target http(s) URL")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds (default: 10)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    try:
        result = check_url(args.url, timeout=args.timeout)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"URL:        {result.get('finalUrl', result['url'])}")
        print(f"Status:     {result.get('httpStatus', 'unreachable')}")
        print(f"HTTPS:      {'YES' if result.get('https') else 'NO'}")
        print(f"WPS Inline: {'LIKELY OK' if result['wpsInlineLikely'] else 'BLOCKED / NEEDS FALLBACK'}")
        print(f"PPT Inline: {'LIKELY OK' if result['powerpointInlineLikely'] else 'BLOCKED / NEEDS FALLBACK'}")
        print("Findings:")
        for reason in result["reasons"]:
            print(f"  - {reason}")
        if result.get("note"):
            print(f"Note: {result['note']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
