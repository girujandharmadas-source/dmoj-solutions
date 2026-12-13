#!/usr/bin/env python3
"""Generate an auto-updating SVG bio card for DMOJ user SAE2CATCH."""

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

CARD_WIDTH = 820
PAD_X = 28
MAX_X = CARD_WIDTH - PAD_X  # 792
CCC_S12_TOTAL = 54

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
        return "Physics & Sim"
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


def layout_pills(
    codes: list[str],
    start_x: int,
    start_y: int,
    max_x: int = MAX_X,
    pill_h: int = 22,
    row_gap: int = 6,
    col_gap: int = 6,
) -> tuple[list[tuple[int, int, int, str]], int]:
    """Compute (x, y, width, code) for monospace code pills wrapped within max_x."""
    if not codes:
        return [], start_y

    placements: list[tuple[int, int, int, str]] = []
    x = start_x
    y = start_y
    for code in codes:
        w = max(44, int(round(len(code) * 8.2 + 16)))
        if x > start_x and x + w > max_x:
            x = start_x
            y += pill_h + row_gap
        placements.append((x, y, w, code))
        x += w + col_gap

    end_y = y + pill_h
    return placements, end_y


def build_svg(
    total_solved: int,
    points: float,
    perf_points: float,
    s12_cleared: list[str],
    other_cleared: list[str],
    todo_groups: list[tuple[str, list[str]]],
) -> str:
    """Build a self-contained SVG card with dynamic height and clean wrapping."""
    s12_count = len(s12_cleared)
    s12_remaining = max(0, CCC_S12_TOTAL - s12_count)
    pct = min(100.0, (s12_count / CCC_S12_TOTAL) * 100.0) if CCC_S12_TOTAL else 0.0
    bar_track_w = CARD_WIDTH - (2 * PAD_X)  # 764
    bar_fill_w = max(8, int(round(bar_track_w * (pct / 100.0)))) if s12_count > 0 else 0

    parts: list[str] = []

    # --- Header (y = 22..84) ---
    y_cursor = 44
    parts.append(
        f'<text x="{PAD_X}" y="{y_cursor}" fill="#f0f6fc" font-size="22" font-weight="700" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'{html.escape(USERNAME)}</text>'
    )
    parts.append(
        f'<text x="{PAD_X + 122}" y="{y_cursor - 2}" fill="#8b949e" font-size="13" font-weight="500" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'DMOJ Live Progress &amp; Queue</text>'
    )

    # Right-aligned stat badges
    solved_label = f"{total_solved} Solved"
    pts_label = f"{perf_points:.1f} pp · {points:.1f} pts"
    pts_w = max(126, int(round(len(pts_label) * 7.1 + 22)))
    solved_w = max(86, int(round(len(solved_label) * 7.4 + 22)))
    pts_x = MAX_X - pts_w
    solved_x = pts_x - 8 - solved_w

    parts.append(
        f'<rect x="{solved_x}" y="24" width="{solved_w}" height="26" rx="6" '
        f'fill="#122d22" stroke="#2ea043" stroke-width="1"/>'
    )
    parts.append(
        f'<text x="{solved_x + solved_w / 2:.1f}" y="41" text-anchor="middle" fill="#56d364" '
        f'font-size="12" font-weight="600" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'{html.escape(solved_label)}</text>'
    )
    parts.append(
        f'<rect x="{pts_x}" y="24" width="{pts_w}" height="26" rx="6" '
        f'fill="#152336" stroke="#388bfd" stroke-width="1"/>'
    )
    parts.append(
        f'<text x="{pts_x + pts_w / 2:.1f}" y="41" text-anchor="middle" fill="#79c0ff" '
        f'font-size="12" font-weight="600" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'{html.escape(pts_label)}</text>'
    )

    parts.append(
        f'<text x="{PAD_X}" y="68" fill="#8b949e" font-size="12.5" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'Languages: C++20 (GCC) | Python 3  •  Focus: Competitive Programming, Math &amp; Physics Simulations</text>'
    )
    parts.append(
        f'<line x1="{PAD_X}" y1="84" x2="{MAX_X}" y2="84" stroke="#30363d" stroke-width="1"/>'
    )

    # --- CCC Senior (S1 & S2) Progress (y = 104..166) ---
    y_cursor = 106
    parts.append(
        f'<text x="{PAD_X}" y="{y_cursor}" fill="#e6edf3" font-size="13.5" font-weight="600" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'CCC Senior (S1 &amp; S2) Grind</text>'
    )
    prog_text = f"{s12_count} / {CCC_S12_TOTAL} solved ({s12_remaining} remaining across 2000–2026)"
    parts.append(
        f'<text x="{MAX_X}" y="{y_cursor}" text-anchor="end" fill="#79c0ff" font-size="12.5" font-weight="600" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'{html.escape(prog_text)}</text>'
    )

    bar_y = y_cursor + 10
    parts.append(
        f'<rect x="{PAD_X}" y="{bar_y}" width="{bar_track_w}" height="10" rx="5" fill="#21262d"/>'
    )
    if bar_fill_w > 0:
        parts.append(
            f'<rect x="{PAD_X}" y="{bar_y}" width="{bar_fill_w}" height="10" rx="5" fill="url(#progGrad)"/>'
        )

    parts.append(
        f'<text x="{PAD_X}" y="{bar_y + 28}" fill="#8b949e" font-size="12" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'Targets: CCC Senior → CCO (In progress)  •  NOI Problem Archive (Planned / In progress)</text>'
    )

    y_cursor = bar_y + 42
    parts.append(
        f'<line x1="{PAD_X}" y1="{y_cursor}" x2="{MAX_X}" y2="{y_cursor}" stroke="#30363d" stroke-width="1"/>'
    )

    # --- Cleared Problems ---
    y_cursor += 22
    parts.append(
        f'<text x="{PAD_X}" y="{y_cursor}" fill="#e6edf3" font-size="13.5" font-weight="600" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'Cleared Problems ({total_solved})</text>'
    )
    y_cursor += 10

    cleared_groups = [
        ("CCC S1/S2", s12_cleared),
        ("Other", other_cleared),
    ]
    label_col_w = 112
    pill_start_x = PAD_X + label_col_w

    for label, codes in cleared_groups:
        if not codes:
            continue
        parts.append(
            f'<text x="{PAD_X}" y="{y_cursor + 15}" fill="#8b949e" font-size="12" font-weight="600" '
            f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
            f'{html.escape(label)} ({len(codes)})</text>'
        )
        pills, end_y = layout_pills(codes, pill_start_x, y_cursor)
        for px, py, pw, code in pills:
            parts.append(
                f'<rect x="{px}" y="{py}" width="{pw}" height="22" rx="5" '
                f'fill="#122d22" stroke="#238636" stroke-width="1"/>'
            )
            parts.append(
                f'<text x="{px + pw / 2:.1f}" y="{py + 15}" text-anchor="middle" fill="#7ee787" '
                f'font-size="11.5" font-weight="600" '
                f'font-family="\'Consolas\', \'Courier New\', monospace">'
                f'{html.escape(code)}</text>'
            )
        y_cursor = end_y + 8

    y_cursor += 4
    parts.append(
        f'<line x1="{PAD_X}" y1="{y_cursor}" x2="{MAX_X}" y2="{y_cursor}" stroke="#30363d" stroke-width="1"/>'
    )

    # --- To-Do Queue (Problem Codes Only) ---
    total_todo = sum(len(codes) for _, codes in todo_groups)
    y_cursor += 22
    parts.append(
        f'<text x="{PAD_X}" y="{y_cursor}" fill="#e6edf3" font-size="13.5" font-weight="600" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'To-Do Queue ({total_todo} Codes)</text>'
    )
    y_cursor += 10

    if not todo_groups:
        parts.append(
            f'<text x="{PAD_X}" y="{y_cursor + 15}" fill="#7ee787" font-size="12.5" '
            f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
            f'All queued problems solved!</text>'
        )
        y_cursor += 28
    else:
        for cat, codes in todo_groups:
            parts.append(
                f'<text x="{PAD_X}" y="{y_cursor + 15}" fill="#8b949e" font-size="12" font-weight="600" '
                f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
                f'{html.escape(cat)} ({len(codes)})</text>'
            )
            pills, end_y = layout_pills(codes, pill_start_x, y_cursor)
            for px, py, pw, code in pills:
                parts.append(
                    f'<rect x="{px}" y="{py}" width="{pw}" height="22" rx="5" '
                    f'fill="#161b22" stroke="#30363d" stroke-width="1"/>'
                )
                parts.append(
                    f'<text x="{px + pw / 2:.1f}" y="{py + 15}" text-anchor="middle" fill="#c9d1d9" '
                    f'font-size="11.5" '
                    f'font-family="\'Consolas\', \'Courier New\', monospace">'
                    f'{html.escape(code)}</text>'
                )
            y_cursor = end_y + 8

    # --- Footer ---
    y_cursor += 4
    parts.append(
        f'<line x1="{PAD_X}" y1="{y_cursor}" x2="{MAX_X}" y2="{y_cursor}" stroke="#30363d" stroke-width="1"/>'
    )
    y_cursor += 20
    parts.append(
        f'<text x="{PAD_X}" y="{y_cursor}" fill="#6e7681" font-size="11.5" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'github.com/girujandharmadas-source/dmoj-solutions</text>'
    )
    parts.append(
        f'<text x="{MAX_X}" y="{y_cursor}" text-anchor="end" fill="#6e7681" font-size="11.5" '
        f'font-family="\'Segoe UI\', -apple-system, BlinkMacSystemFont, Ubuntu, sans-serif">'
        f'Auto-synced with DMOJ &amp; GitHub</text>'
    )

    card_height = y_cursor + 18
    body = "\n  ".join(parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_WIDTH}" height="{card_height}" viewBox="0 0 {CARD_WIDTH} {card_height}" role="img" aria-label="SAE2CATCH DMOJ Bio Progress Card">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="progGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#388bfd"/>
      <stop offset="100%" stop-color="#2ea043"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{CARD_WIDTH - 1}" height="{card_height - 1}" rx="12" fill="url(#bgGrad)" stroke="#30363d" stroke-width="1"/>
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

    s12_pattern = re.compile(r"^ccc\d{2}s[12]$")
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
