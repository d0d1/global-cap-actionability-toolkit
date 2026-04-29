from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from defusedxml import ElementTree

CAP_NS = "urn:oasis:names:tc:emergency:cap:1.2"
TOP_LEVEL_REQUIRED = ["identifier", "sender", "sent", "status", "msgType", "scope"]
INFO_REQUIRED = ["category", "event", "urgency", "severity", "certainty"]


@dataclass(frozen=True)
class ComponentResult:
    component: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class FileReport:
    path: str
    passed: bool
    components: list[ComponentResult]


def check_cap_file(path: Path) -> FileReport:
    """Check one local CAP XML file without fetching any network resources."""

    path_text = str(path)
    if path_text.startswith(("http://", "https://", "http:/", "https:/")):
        return FileReport(
            str(path),
            False,
            [
                ComponentResult(
                    "local_file_only",
                    False,
                    "URL input is intentionally unsupported; check local XML files only.",
                )
            ],
        )

    try:
        root = ElementTree.parse(path).getroot()
    except (ElementTree.ParseError, OSError) as exc:
        return FileReport(
            str(path),
            False,
            [ComponentResult("cap_xml_parseable", False, f"Could not parse XML: {exc}")],
        )

    components = [
        _check_cap_root(root),
        _check_required_fields(root),
        _check_language(root),
        _check_temporal(root),
        _check_area(root),
    ]
    return FileReport(str(path), all(component.passed for component in components), components)


def reports_to_rows(reports: list[FileReport]) -> list[dict[str, str]]:
    rows = []
    for report in reports:
        for component in report.components:
            rows.append(
                {
                    "path": report.path,
                    "component": component.component,
                    "status": "pass" if component.passed else "fail",
                    "detail": component.detail,
                }
            )
    return rows


def _check_cap_root(root: ElementTree.Element) -> ComponentResult:
    if _local_name(root.tag) != "alert":
        return ComponentResult("cap_xml_parseable", False, "Root element is not CAP alert.")
    if _namespace(root.tag) != CAP_NS:
        return ComponentResult(
            "cap_xml_parseable",
            False,
            f"Root namespace is {_namespace(root.tag) or 'missing'}, expected {CAP_NS}.",
        )
    return ComponentResult("cap_xml_parseable", True, "CAP 1.2 alert root parsed.")


def _check_required_fields(root: ElementTree.Element) -> ComponentResult:
    missing = [field for field in TOP_LEVEL_REQUIRED if not _text(root, field)]
    infos = _children(root, "info")
    if not infos:
        missing.append("info")
    else:
        for field in INFO_REQUIRED:
            if not any(_text(info, field) for info in infos):
                missing.append(f"info/{field}")
    if missing:
        return ComponentResult(
            "required_fields_present",
            False,
            "Missing required CAP fields: " + ", ".join(sorted(missing)),
        )
    return ComponentResult("required_fields_present", True, "Required CAP fields are present.")


def _check_language(root: ElementTree.Element) -> ComponentResult:
    if any(_text(info, "language") for info in _children(root, "info")):
        return ComponentResult("language_explicit", True, "At least one info block has language.")
    return ComponentResult("language_explicit", False, "No explicit info/language value found.")


def _check_temporal(root: ElementTree.Element) -> ComponentResult:
    sent = _parse_cap_datetime(_text(root, "sent"))
    if sent is None:
        return ComponentResult("temporal_coherent", False, "sent is missing or not parseable.")

    failures: list[str] = []
    for info in _children(root, "info"):
        effective = _parse_cap_datetime(_text(info, "effective"))
        onset = _parse_cap_datetime(_text(info, "onset"))
        expires = _parse_cap_datetime(_text(info, "expires"))
        if _text(info, "effective") and effective is None:
            failures.append("effective is not parseable")
        if _text(info, "onset") and onset is None:
            failures.append("onset is not parseable")
        if _text(info, "expires") and expires is None:
            failures.append("expires is not parseable")
        if effective and expires and expires <= effective:
            failures.append("expires is not after effective")
        if onset and expires and expires <= onset:
            failures.append("expires is not after onset")
        if effective and onset and onset < effective:
            failures.append("onset is before effective")
    if failures:
        return ComponentResult("temporal_coherent", False, "; ".join(sorted(set(failures))))
    return ComponentResult("temporal_coherent", True, "Temporal fields are parseable and coherent.")


def _check_area(root: ElementTree.Element) -> ComponentResult:
    for info in _children(root, "info"):
        for area in _children(info, "area"):
            if _text(area, "polygon") or _text(area, "circle"):
                return ComponentResult(
                    "area_actionable", True, "Area includes polygon or circle geometry."
                )
            if any(_text(geocode, "value") for geocode in _children(area, "geocode")):
                return ComponentResult("area_actionable", True, "Area includes geocode value.")
    return ComponentResult(
        "area_actionable",
        False,
        "No polygon, circle, or geocode value found in CAP area blocks.",
    )


def _parse_cap_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = f"{normalized[:-1]}+00:00"
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


def _children(element: ElementTree.Element, local_name: str) -> list[ElementTree.Element]:
    return [child for child in list(element) if _local_name(child.tag) == local_name]


def _text(element: ElementTree.Element, local_name: str) -> str | None:
    for child in _children(element, local_name):
        if child.text and child.text.strip():
            return child.text.strip()
    return None


def _local_name(tag: str) -> str:
    return tag.rsplit("}", maxsplit=1)[-1]


def _namespace(tag: str) -> str | None:
    if tag.startswith("{") and "}" in tag:
        return tag[1:].split("}", maxsplit=1)[0]
    return None


def _as_json(reports: list[FileReport]) -> str:
    return json.dumps([asdict(report) for report in reports], indent=2)


def _write_csv(reports: list[FileReport]) -> str:
    rows = reports_to_rows(reports)
    if not rows:
        return ""
    fieldnames = ["path", "component", "status", "detail"]
    from io import StringIO

    handle = StringIO()
    writer = csv.DictWriter(handle, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    return handle.getvalue()


def _as_text(reports: list[FileReport]) -> str:
    lines = []
    for report in reports:
        lines.append(f"{'PASS' if report.passed else 'FAIL'} {report.path}")
        for component in report.components:
            status = "PASS" if component.passed else "FAIL"
            lines.append(f"  {status} {component.component}: {component.detail}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cap-toolkit")
    subparsers = parser.add_subparsers(dest="command")
    check = subparsers.add_parser("check", help="Check local CAP XML files.")
    check.add_argument("paths", nargs="+", help="Local XML file paths. URLs are rejected.")
    check.add_argument("--format", choices=["text", "json", "csv"], default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "check":
        parser.print_help()
        return 0

    reports = [check_cap_file(Path(path)) for path in args.paths]
    outputters: dict[str, Any] = {"text": _as_text, "json": _as_json, "csv": _write_csv}
    print(outputters[args.format](reports))
    return 0 if all(report.passed for report in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
