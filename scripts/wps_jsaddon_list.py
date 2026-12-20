#!/usr/bin/env python3
"""Locate WPS Office JS add-ons directory and list installed add-ins from publish.xml.

Works across Windows, macOS, and Linux (including UOS and Kylin OS) with Python 3 stdlib only.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


def default_jsaddons_candidates(target_os: str | None = None) -> list[Path]:
    sys_name = (target_os or platform.system()).lower()
    home = Path.home()

    if sys_name in ("windows", "win32"):
        appdata = os.environ.get("APPDATA")
        return [Path(appdata) / "kingsoft" / "wps" / "jsaddons"] if appdata else []

    if sys_name in ("darwin", "macos", "mac"):
        return [
            home / "Library" / "Containers" / "com.kingsoft.wpsoffice.mac" / "Data" / ".kingsoft" / "wps" / "jsaddons",
            home / "Library" / "Containers" / "YK4WKE5WAM.wpsoffice" / "Data" / ".kingsoft" / "wps" / "jsaddons",
        ]

    # Linux (including Tongxin UOS and Kylin OS)
    return [home / ".local" / "share" / "Kingsoft" / "wps" / "jsaddons"]


def read_disabled_names(jsaddons_dir: Path) -> set[str]:
    auth_path = jsaddons_dir / "authaddin.json"
    disabled: set[str] = set()
    try:
        if not auth_path.is_file():
            return disabled
        data = json.loads(auth_path.read_text(encoding="utf-8"))
        entries = data if isinstance(data, list) else data.get("addins", []) if isinstance(data, dict) else []
        for item in entries:
            if not isinstance(item, dict):
                continue
            enabled = item.get("enable", item.get("enabled", True))
            if enabled is False or str(enabled).lower() in ("false", "0", "disable", "disabled"):
                name = str(item.get("name") or "").strip()
                if name:
                    disabled.add(name)
    except Exception:
        pass
    return disabled


def parse_jsaddons_dir(jsaddons_dir: Path) -> dict[str, Any]:
    publish_xml = jsaddons_dir / "publish.xml"
    disabled_names = read_disabled_names(jsaddons_dir)
    addons: list[dict[str, Any]] = []
    error_msg: str | None = None

    try:
        dir_exists = jsaddons_dir.is_dir()
        publish_exists = publish_xml.is_file()
    except PermissionError as err:
        return {
            "directory": str(jsaddons_dir),
            "dirExists": None,
            "publishXmlExists": None,
            "error": f"Permission denied reading directory ({err}). On macOS, grant Terminal Full Disk Access or pass --dir.",
            "addons": [],
        }

    if publish_exists:
        try:
            raw_xml = publish_xml.read_text(encoding="utf-8", errors="replace")
            root = ET.fromstring(raw_xml)
        except PermissionError as err:
            error_msg = f"Permission denied reading publish.xml ({err}). On macOS, grant Terminal access to WPS container or pass --dir."
        except ET.ParseError as err:
            error_msg = f"Failed to parse publish.xml: {err}"
        else:
            for elem in root.iter():
                tag = elem.tag.lower()
                if tag not in ("jsplugin", "jspluginonline"):
                    continue
                name = (elem.attrib.get("name") or "").strip()
                version = (elem.attrib.get("version") or "").strip()
                addon_type = (elem.attrib.get("type") or "").strip()
                url = (elem.attrib.get("url") or "").strip()
                enable_attr = (elem.attrib.get("enable") or "").strip().lower()
                online = tag == "jspluginonline"
                local_dir_name = f"{name}_{version}" if (not online and name and version) else ""
                try:
                    local_exists = bool(local_dir_name and (jsaddons_dir / local_dir_name).is_dir())
                except PermissionError:
                    local_exists = False
                enabled = (not enable_attr or enable_attr.startswith("enable") or enable_attr == "true") and (
                    name not in disabled_names
                )
                addons.append(
                    {
                        "name": name,
                        "version": version,
                        "hostType": addon_type or "unknown",
                        "mode": "online" if online else "local",
                        "enabled": enabled,
                        "localDir": local_dir_name or None,
                        "localDirExists": local_exists if not online else None,
                        "url": url or None,
                    }
                )

    return {
        "directory": str(jsaddons_dir),
        "dirExists": dir_exists,
        "publishXmlExists": publish_exists,
        "error": error_msg,
        "addons": addons,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="List WPS Office JS add-ins registered in publish.xml (Windows / macOS / Linux / UOS / Kylin)."
    )
    parser.add_argument("--dir", type=Path, help="Explicit jsaddons directory path")
    parser.add_argument(
        "--os",
        choices=("windows", "macos", "linux"),
        help="Override detected OS for default path resolution",
    )
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    candidates = [args.dir] if args.dir else default_jsaddons_candidates(args.os)
    reports = [parse_jsaddons_dir(c) for c in candidates]

    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
        return 0

    for rep in reports:
        print(f"Directory:   {rep['directory']}")
        dir_label = "YES" if rep["dirExists"] is True else ("no" if rep["dirExists"] is False else "unknown")
        pub_label = "YES" if rep["publishXmlExists"] is True else ("no" if rep["publishXmlExists"] is False else "unknown")
        print(f"Dir exists:  {dir_label} | publish.xml: {pub_label}")
        if rep.get("error"):
            print(f"  [!] {rep['error']}\n")
            continue
        if not rep["addons"]:
            print("  (no JS add-ins listed)\n")
            continue
        for item in rep["addons"]:
            local_note = ""
            if item["mode"] == "local":
                local_note = f" | folder={'OK' if item['localDirExists'] else 'MISSING'}({item['localDir']})"
            print(
                f"  - {item['name']} v{item['version']} [{item['hostType']}/{item['mode']}] "
                f"enabled={'YES' if item['enabled'] else 'NO'}{local_note}"
            )
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
