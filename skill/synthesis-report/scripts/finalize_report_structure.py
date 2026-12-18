#!/usr/bin/env python
"""Normalize only the report title and summary heading without changing report prose."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--title", required=True, help="H1 title text, without the leading #")
    args = parser.parse_args()

    lines = args.report.read_text(encoding="utf-8-sig").splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith("# "):
        lines.pop(0)
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].strip() == "## 요약":
        lines.pop(0)
    while lines and not lines[0].strip():
        lines.pop(0)

    normalized = [f"# {args.title.strip()}", "", "## 요약", ""] + lines
    args.report.write_text("\n".join(normalized).rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
