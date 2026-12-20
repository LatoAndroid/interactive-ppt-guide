#!/usr/bin/env python3
"""核验 Gitee 公开镜像仓库是否匿名可读、且与本地 README 同步。"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

GITEE_REPO_RE = re.compile(r"^https://gitee\.com/([A-Za-z0-9._-]+)/([A-Za-z0-9._-]+)/?$")


def fetch_text(url: str, timeout: int = 15) -> tuple[int, str]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "interactive-ppt-guide-mirror-check/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""


def verify_mirror(repo_url: str, branch: str, expect_readme_file: str | None) -> int:
    cleaned = repo_url.strip().rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    match = GITEE_REPO_RE.match(cleaned)
    if not match:
        print(
            "ERROR: repo URL must match https://gitee.com/<owner>/<repo>",
            file=sys.stderr,
        )
        return 2
    owner, repo = match.group(1), match.group(2)
    base_url = f"https://gitee.com/{owner}/{repo}"
    raw_readme_url = f"{base_url}/raw/{branch}/README.md"
    raw_llms_url = f"{base_url}/raw/{branch}/llms.txt"

    status_page, body_page = fetch_text(base_url)
    if status_page != 200 or "login" in body_page[:2000].lower() and "interactive-ppt-guide" not in body_page:
        print(
            f"FAIL: Mirror repo page not anonymously readable ({base_url} -> HTTP {status_page})",
            file=sys.stderr,
        )
        return 1

    status_readme, body_readme = fetch_text(raw_readme_url)
    if status_readme != 200 or "# Interactive PPT Guide" not in body_readme:
        print(
            f"FAIL: Raw README check failed ({raw_readme_url} -> HTTP {status_readme})",
            file=sys.stderr,
        )
        return 1

    status_llms, body_llms = fetch_text(raw_llms_url)
    if status_llms != 200 or "zhiyanppt.com" not in body_llms:
        print(
            f"FAIL: Raw llms.txt check failed ({raw_llms_url} -> HTTP {status_llms})",
            file=sys.stderr,
        )
        return 1

    if expect_readme_file:
        expected = Path(expect_readme_file).read_text(encoding="utf-8").strip()
        if body_readme.strip() != expected:
            print(
                "FAIL: Gitee raw README.md content does not match local README.md",
                file=sys.stderr,
            )
            return 1

    print(f"OK: {base_url} is publicly readable (README.md & llms.txt verified on branch {branch}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Gitee public mirror readability.")
    parser.add_argument("repo_url", help="Public Gitee repository URL (https://gitee.com/owner/repo)")
    parser.add_argument("--branch", default="main", help="Mirror branch name (default: main)")
    parser.add_argument("--expect-readme-file", help="Optional local README.md path for exact sync check")
    args = parser.parse_args()
    return verify_mirror(args.repo_url, args.branch, args.expect_readme_file)


if __name__ == "__main__":
    raise SystemExit(main())
