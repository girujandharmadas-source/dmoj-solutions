#!/usr/bin/env python3
"""Generate an auto-updating B&W SVG bio card for DMOJ user SAE2CATCH."""

from __future__ import annotations

import html
import json
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = "SAE2CATCH"
DMOJ_API_URL = f"https://dmoj.ca/api/v2/user/{USERNAME}"
REPO_ROOT = Path(__file__).resolve().parent.parent
TODO_PATH = REPO_ROOT / "todo" / "README.md"
OUTPUT_SVG = REPO_ROOT / "assets" / "dmoj-bio-card.svg"

CARD_WIDTH = 720
CCC_S12_TOTAL = 54
FONT_SANS = "'Lato', 'Segoe UI', Arial, sans-serif"
FONT_MONO = "'Consolas', 'Courier New', monospace"

IGNORED_PREFIXES = ("todo/", "scripts/", "assets/", ".github/")


def fetch_dmoj_profile() -> dict:
    """Fetch live user stats from DMOJ API v2 with graceful fallback."""
    req = urllib.request.Request(
        DMOJ_API_URL,
        headers={"User-Agent": "dmoj-solutions-bio-card/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        obj = payload.get("data", {}).get("object", {})
        if isinstance(obj, dict) and obj:
            return obj
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        pass
    return {}


def get_tracked_solution_codes() -> set[str]:
    """Scan git-tracked Python files for 'Problem Code: <code>' docstrings."""
    codes: set[str] = set()
    try:
        res = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "ls-files", "*.py"],
            capture_output=True,
            text=True,
            check=True,
        )
        rel_paths = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    except (subprocess.SubprocessError, OSError):
        rel_paths = []

    pattern = re.compile(r"Problem Code:\s*([A-Za-z0-9_]+)")
    for rel in rel_paths:
        norm = rel.replace("\\", "/")
        if norm.startswith(IGNORED_PREFIXES):
            continue
        file_path = REPO_ROOT / rel
        if not file_path.is_file():
            continue
        try:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        match = pattern.search(text[:1000])
        if match:
            codes.add(match.group(1).strip().lower())
    return codes


def normalize_category(heading: str) -> str:
    """Map todo/README.md headings to concise card category labels."""
    lower = heading.lower()
    if "ccc senior" in lower:
        return "CCC Senior"
    if "physics" in lower or "simulation" in lower or "quantum" in lower:
        return "Physics & Simulation"
    if "geometry" in lower:
        return "Geometry"
    if "classic" in lower:
        return "Classic"
    cleaned = re.sub(r"^\d+\.\s*", "", heading).strip()
    cleaned = re.sub(r"\s*\(\d+\)\s*$", "", cleaned).strip()
    return cleaned or "Other"


def sync_and_parse_todo(solved_codes: set[str]) -> list[tuple[str, list[str]]]:
    """Check off solved items in todo/README.md and return remaining codes by category."""
    if not TODO_PATH.is_file():
        return []

    raw_text = TODO_PATH.read_text(encoding="utf-8")
    lines = raw_text.splitlines(keepends=True)

    heading_re = re.compile(r"^##\s+(.+)$")
    item_re = re.compile(r"^(\s*-\s+\[)([ xX])(\]\s+`([^`]+)`.*)$")

    current_cat: str | None = None
    grouped: dict[str, list[str]] = {}
    order: list[str] = []
    updated_lines: list[str] = []
    changed = False

    for line in lines:
        stripped = line.rstrip("\r\n")
        h_match = heading_re.match(stripped)
        if h_match:
            current_cat = normalize_category(h_match.group(1).strip())
            if current_cat not in grouped:
                grouped[current_cat] = []
                order.append(current_cat)
            updated_lines.append(line)
            continue

        i_match = item_re.match(stripped)
        if i_match:
            prefix, mark, suffix, code = i_match.groups()
            code_clean = code.strip().lower()
            is_done = mark.lower() == "x" or code_clean in solved_codes
            if is_done and mark == " ":
                newline = line[len(stripped):]
                updated_lines.append(f"{prefix}x{suffix}{newline}")
                changed = True
            else:
                updated_lines.append(line)

            if not is_done:
                cat = current_cat or "Queue"
                if cat not in grouped:
                    grouped[cat] = []
                    order.append(cat)
                grouped[cat].append(code.strip())
            continue

        updated_lines.append(line)

    if changed:
        TODO_PATH.write_text("".join(updated_lines), encoding="utf-8")

    return [(cat, grouped[cat]) for cat in order if grouped[cat]]


def wrap_code_lines(label: str, codes: list[str], max_chars: int = 74) -> list[list[str]]:
    """Pack comma-separated codes into wrapped lines within max_chars."""
    if not codes:
        return []

    lines: list[list[str]] = []
    current: list[str] = []
    prefix_len = len(label) + 1  # space after label on line 1

    for code in codes:
        candidate = ", ".join(current + [code])
        limit = max_chars - prefix_len if not lines else max_chars
        if current and len(candidate) > limit:
            lines.append(current)
            current = [code]
        else:
            current.append(code)

    if current:
        lines.append(current)
    return lines


def build_svg(
    total_solved: int,
    points: float,
    perf_points: float,
    s12_cleared: list[str],
    other_cleared: list[str],
    todo_groups: list[tuple[str, list[str]]],
) -> str:
    """Build a plain black-and-white SVG matching DMOJ's native profile UI."""
    s12_count = len(s12_cleared)
    s12_remaining = max(0, CCC_S12_TOTAL - s12_count)
    line_h = 22
    parts: list[str] = []
    y = 26

    def add_heading(title: str) -> None:
        nonlocal y
        parts.append(
            f'<text x="4" y="{y}" fill="#222222" font-size="18" font-weight="700" '
            f'font-family="{FONT_SANS}">{html.escape(title)}</text>'
        )
        parts.append(
            f'<line x1="4" y1="{y + 7}" x2="{CARD_WIDTH - 4}" y2="{y + 7}" '
            f'stroke="#cccccc" stroke-width="1"/>'
        )
        y += 28

    def add_bullet(label: str, value: str, nested: bool = False) -> None:
        nonlocal y
        bx = 36 if nested else 16
        tx = 50 if nested else 30
        glyph = "◦" if nested else "•"
        parts.append(
            f'<text x="{bx}" y="{y}" fill="#333333" font-size="14" '
            f'font-family="{FONT_SANS}">{glyph}</text>'
        )
        if label:
            parts.append(
                f'<text x="{tx}" y="{y}" fill="#333333" font-size="14" '
                f'font-family="{FONT_SANS}">'
                f'<tspan font-weight="700" fill="#222222">{html.escape(label)}</tspan> '
                f'{html.escape(value)}</text>'
            )
        else:
            parts.append(
                f'<text x="{tx}" y="{y}" fill="#333333" font-size="14" '
                f'font-family="{FONT_SANS}">{html.escape(value)}</text>'
            )
        y += line_h

    def add_code_bullet(label: str, codes: list[str], nested: bool = False) -> None:
        nonlocal y
        bx = 36 if nested else 16
        tx = 50 if nested else 30
        glyph = "◦" if nested else "•"
        wrapped = wrap_code_lines(label, codes, max_chars=70 if nested else 74)
        parts.append(
            f'<text x="{bx}" y="{y}" fill="#333333" font-size="14" '
            f'font-family="{FONT_SANS}">{glyph}</text>'
        )
        if not wrapped:
            parts.append(
                f'<text x="{tx}" y="{y}" fill="#333333" font-size="14" '
                f'font-family="{FONT_SANS}">'
                f'<tspan font-weight="700" fill="#222222">{html.escape(label)}</tspan> None</text>'
            )
            y += line_h
            return

        for idx, chunk in enumerate(wrapped):
            codes_str = ", ".join(chunk)
            if idx < len(wrapped) - 1:
                codes_str += ","
            if idx == 0:
                parts.append(
                    f'<text x="{tx}" y="{y}" fill="#333333" font-size="14" '
                    f'font-family="{FONT_SANS}">'
                    f'<tspan font-weight="700" fill="#222222">{html.escape(label)}</tspan> '
                    f'<tspan font-family="{FONT_MONO}" font-size="13" fill="#222222">'
                    f'{html.escape(codes_str)}</tspan></text>'
                )
            else:
                parts.append(
                    f'<text x="{tx}" y="{y}" fill="#222222" font-size="13" '
                    f'font-family="{FONT_MONO}">{html.escape(codes_str)}</text>'
                )
            y += line_h

    # 1. About Me
    add_heading("About Me")
    add_bullet("Languages:", "C++20 (GCC) | Python 3")
    add_bullet("GitHub:", "girujandharmadas-source")
    add_bullet("Focus:", "Competitive programming, and math & physics simulations")
    y += 10

    # 2. Current Goals & Progress
    add_heading("Current Goals & Progress")
    add_bullet("Total Solved:", f"{total_solved} ({points:.1f} pts | {perf_points:.1f} pp)")
    add_bullet(
        "CCC Senior (S1 & S2):",
        f"{s12_count} / {CCC_S12_TOTAL} solved ({s12_remaining} remaining across 2000–2026)",
    )
    add_code_bullet("Cleared:", s12_cleared, nested=True)
    add_code_bullet("Other Cleared:", other_cleared)
    add_bullet("CCO (Canadian Computing Olympiad):", "In progress")
    add_bullet("NOI (National Olympiad in Informatics):", "Planned / In progress")
    y += 10

    # 3. Contest Targets
    add_heading("Contest Targets")
    add_bullet("", "CCC Senior --> CCO")
    add_bullet("", "NOI problem archive grind")
    y += 10

    # 4. To-Do
    add_heading("To-Do")
    if not todo_groups:
        add_bullet("", "All queued problems solved!")
    else:
        for cat, codes in todo_groups:
            add_code_bullet(f"{cat}:", codes)

    card_height = y + 4
    body = "\n  ".join(parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_WIDTH}" height="{card_height}" viewBox="0 0 {CARD_WIDTH} {card_height}" role="img" aria-label="SAE2CATCH DMOJ Bio">
  <rect x="0" y="0" width="{CARD_WIDTH}" height="{card_height}" fill="#ffffff"/>
  {body}
</svg>
"""


def main() -> None:
    profile = fetch_dmoj_profile()
    api_solved = {
        str(code).strip().lower()
        for code in profile.get("solved_problems", [])
        if str(code).strip()
    }
    repo_solved = get_tracked_solution_codes()
    solved_codes = api_solved | repo_solved

    todo_groups = sync_and_parse_todo(solved_codes)

    s12_pattern = re.compile(r"^ccc(?:0\d|1\d|2[0-6])s[12]$")
    s12_cleared = sorted(c for c in solved_codes if s12_pattern.match(c))
    other_cleared = sorted(c for c in solved_codes if not s12_pattern.match(c))

    total_solved = len(solved_codes)
    points = float(profile.get("points") or 0.0)
    perf_points = float(profile.get("performance_points") or 0.0)

    svg_content = build_svg(
        total_solved=total_solved,
        points=points,
        perf_points=perf_points,
        s12_cleared=s12_cleared,
        other_cleared=other_cleared,
        todo_groups=todo_groups,
    )

    OUTPUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_SVG.write_text(svg_content, encoding="utf-8")


if __name__ == "__main__":
    main()
