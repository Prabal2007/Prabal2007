"""Build the profile's responsive four-panel overview and contribution map."""

import re
from collections import Counter
from datetime import date, timedelta
from html.parser import HTMLParser
from math import pi

from artwork import (
    AMBER,
    CYAN,
    MUTED,
    ROOT,
    VIOLET,
    WHITE,
    group,
    label,
    svg,
    tile,
)


class Calendar(HTMLParser):
    """Join the contribution cells to their accessible count labels by element ID."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and attrs.get("data-date") and attrs.get("data-level"):
            self.cells[attrs["id"]] = (
                date.fromisoformat(attrs["data-date"]),
                int(attrs["data-level"]),
            )
        if tag == "tool-tip":
            self.tooltip = attrs.get("for")

    def handle_data(self, data):
        if self.tooltip:
            match = re.match(r"(No|[0-9,]+) contributions? on ", data.strip())
            if match:
                self.counts[self.tooltip] = (
                    0 if match[1] == "No" else int(match[1].replace(",", ""))
                )

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip = None

    def history(self, today):
        days = {
            day: (level, self.counts[key]) for key, (day, level) in self.cells.items()
        }
        last = max(days)
        if not today - timedelta(days=1) <= last <= today + timedelta(days=1):
            raise ValueError("Unexpected contribution calendar end date")
        # GitHub returns 365 or 366 daily cells, with Sunday as the first row.
        history = [
            (last - timedelta(days=i), *days[last - timedelta(days=i)])
            for i in reversed(range(365))
        ]
        if any(
            not 0 <= level <= 4 or bool(count) != bool(level)
            for _, level, count in history
        ):
            raise ValueError("Inconsistent public contribution calendar")
        return history


def heatmap(history, mobile):
    w, h = (420, 212) if mobile else (1060, 225)
    colors = ["#242f3b", "#225873", "#259aa9", "#39dbe2", "#bd87fa"]
    days = history[-(15 * 7 + (history[-1][0].weekday() + 1) % 7 + 1) :]
    start = days[0][0]
    total = sum(count for _, _, count in days)
    art = tile(w, h)
    art += label(19, 35, "GitHub activity", 21, WHITE, 700, mono=True)
    art += label(w - 18, 34, "16 weeks", 16, CYAN, 600, mono=True, anchor="end")
    for i, (day, level, _) in enumerate(days):
        col, row = divmod(i, 7)
        x = 21 + col * 24 if mobile else 654 + col * 24
        y = (56 if mobile else 61) + row * 16
        art += f'<rect x="{x}" y="{y}" width="19" height="12" rx="2" fill="{colors[level]}"/>'
    if mobile:
        art += label(21, 192, f"{total} contributions", 17, WHITE, 600)
        art += label(
            399, 192, days[-1][0].strftime("%d %b %Y"), 14, MUTED, anchor="end"
        )
    else:
        art += label(22, 118, str(total), 55, CYAN, 700, mono=True)
        art += label(
            22, 152, "contributions over the last 16 calendar weeks", 21, WHITE, 500
        )
        art += label(
            22, 193, f"{start:%d %b %Y} – {days[-1][0]:%d %b %Y}", 16, MUTED, mono=True
        )
    return svg(
        w,
        h,
        "GitHub activity",
        f"{total} contributions in the last sixteen calendar weeks.",
        art,
    )


def stack(width):
    custom = {
        "JavaScript": '<rect width="24" height="24" rx="2" fill="#f2d365"/>'
        + label(21, 20, "JS", 13, "#191919", 700, anchor="end"),
        "Git": '<path d="M12 0 24 12 12 24 0 12Z" fill="#ff8565"/><path d="M7 5l9 9M11 9v9" stroke="#21232b" stroke-width="2"/><g fill="#21232b"><circle cx="11" cy="9" r="2.2"/><circle cx="11" cy="17" r="2.2"/><circle cx="17" cy="15" r="2.2"/></g>',
        "JUnit": '<circle cx="12" cy="12" r="10" stroke="#ff95ae" fill="none" stroke-width="2"/><path d="m6 12 4 4 8-9" stroke="#ff95ae" fill="none" stroke-width="2.7"/>',
        "Retrofit": '<path d="M3 7h18l-5-5M21 17H3l5 5" fill="none" stroke="#65dcf5" stroke-linejoin="round" stroke-width="2.6"/>',
    }
    rows = [
        [("Kotlin", 99), ("Android", 113), ("Python", 105), ("React", 94)],
        [("JavaScript", 134), ("Flask", 92), ("Retrofit", 110), ("Git", 74)],
        [("GitHub Actions", 170), ("JUnit", 94)],
    ]
    if width < 500:
        rows = [
            rows[0][:3],
            [rows[0][3], *rows[1][:2]],
            [rows[1][2], rows[1][3], rows[2][0]],
        ]
    art = ""
    for j, row in enumerate(rows):
        x = 18
        for name, size in row:
            icon = custom.get(name)
            if not icon:
                source = (
                    ROOT
                    / "assets"
                    / "skills"
                    / (name.lower().replace(" ", "") + ".svg")
                )
                markup = source.read_text(encoding="utf-8")
                icon = re.search(r"<g .*?</g>", markup, re.DOTALL)[0].replace(
                    'transform="translate(50 10)"', ""
                )
            badge = tile(size, 32, "#111820", "#35414f", 6)
            badge += f'<g transform="translate(9 6) scale(.8)">{icon}</g>'
            badge += label(35, 22, name, 16.5, WHITE, 500)
            art += group(x, 47 + j * 39, badge)
            x += size + 8
    return art


def statistics(width, metrics, history):
    art = ""
    weekly = Counter()
    for day, _, count in history:
        weekly[day - timedelta(days=(day.weekday() + 1) % 7)] += count
    weeks = list(weekly.values())[-16:]
    pairs = [
        ("Contribs (1y)", sum(n for _, _, n in history)),
        ("Public repos", metrics["repos"]),
        ("Merged PRs", metrics["merged"]),
        ("PR repos", metrics["collaborators"]),
    ]
    for i, (key, n) in enumerate(pairs):
        x = 19 + i * (width - 24) / 4
        art += label(x, 66, key, 14 if width < 500 else 16, MUTED, 500)
        art += label(x, 96, f"{n:,}", 25, WHITE, 700, mono=True)
    art += label(19, 130, "Contributions", 15, MUTED)
    art += label(19, 151, "16 weeks", 14, CYAN, 500, mono=True)
    chart_start = 146
    points = [
        (
            chart_start + i * (width - chart_start - 24) / 15,
            150 - 40 * n / max(max(weeks), 1),
        )
        for i, n in enumerate(weeks)
    ]
    curve = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    art += '<defs><linearGradient id="activity" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#29d7ed" stop-opacity=".42"/><stop offset="1" stop-color="#29d7ed" stop-opacity=".02"/></linearGradient></defs>'
    art += f'<path d="{curve} V157 H{chart_start}Z" fill="url(#activity)"/><path d="{curve}" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linejoin="round"/>'
    x, y = points[-1]
    return (
        art
        + f'<circle cx="{x}" cy="{y}" r="4.3" fill="{CYAN}" stroke="#111921" stroke-width="1.2"/>'
    )


def languages(width, counts):
    compact = width < 500
    total = sum(n for _, n in counts)
    if not total:
        raise ValueError("No public language data")
    segments = (
        counts[:5]
        if len(counts) <= 5
        else counts[:4] + [("Other", sum(n for _, n in counts[4:]))]
    )
    colors = [CYAN, "#b572ff", "#559eee", "#eaad80", "#6693a8"]
    radius = 40 if compact else 44
    cx, cy = radius + 27, 108
    length = 2 * pi * radius
    offset = 0
    art = ""
    for i, (name, n) in enumerate(segments):
        ratio = n / total
        band = ratio * length
        color = colors[i]
        gap = min(1.8, band * 0.14)
        art += f'<circle transform="rotate(-90 {cx} {cy})" cx="{cx}" cy="{cy}" r="{radius}" stroke="{color}" stroke-width="21" fill="none" stroke-dasharray="{band - gap:.3f} {length:.3f}" stroke-dashoffset="{-offset:.3f}"/>'
        offset += band
        y = 63 + i * 23
        x = 140 if compact else 157
        art += f'<circle cx="{x}" cy="{y - 5}" r="5" fill="{color}"/>'
        art += label(
            x + 13,
            y,
            name if len(name) <= 11 else name[:10] + "…",
            15 if compact else 16.5,
        )
        start = x + 115
        available = width - start - 82
        art += f'<rect x="{start}" y="{y - 10}" width="{available}" height="9" rx="4.5" fill="#2a3644"/><rect x="{start}" y="{y - 10}" width="{max(2, available * ratio):.2f}" height="9" rx="4.5" fill="{color}"/>'
        art += label(
            width - 17,
            y,
            f"{ratio:.1%}",
            14.5 if compact else 16,
            MUTED,
            500,
            mono=True,
            anchor="end",
        )
    return art


def focus(width):
    topics = [
        ("Android", "CF Rivals in Kotlin"),
        ("Practice", "Algorithms and contests"),
        ("Open source", "Multilingual voice & chat"),
    ]
    art = label(19, 64, "$ cat focus.txt", 16, MUTED, mono=True)
    for i, (left, right) in enumerate(topics):
        y = 94 + 30 * i
        art += label(
            19,
            y,
            left,
            15.5 if width < 500 else 17,
            [CYAN, VIOLET, AMBER][i],
            600,
            mono=True,
        )
        art += label(
            150 if width < 500 else 165, y, right, 16 if width < 500 else 18, WHITE
        )
    return art


def overview(metrics, history, mobile=False):
    width = 420 if mobile else 522
    h = 174
    panels = [
        ("Tech stack", stack(width)),
        ("GitHub stats", statistics(width, metrics, history)),
        ("Top languages", languages(width, metrics["languages"])),
        ("Current focus", focus(width)),
    ]
    body = ""
    for i, (title, content) in enumerate(panels):
        x = 0 if mobile else i % 2 * (width + 16)
        y = (i if mobile else i // 2) * (h + 14)
        panel = tile(width, h) + label(19, 32, title, 21, WHITE, 700, mono=True)
        if i == 1:
            panel += label(
                width - 18,
                31,
                history[-1][0].strftime("%d %b %Y"),
                14,
                MUTED,
                mono=True,
                anchor="end",
            )
        if i == 2:
            panel += label(
                width - 18, 31, "Original repos · bytes", 13.5, MUTED, anchor="end"
            )
        body += group(x, y, panel + content)
    description = (
        f"{sum(n for _, _, n in history)} contributions in the past year, {metrics['repos']} public repositories, "
        f"{metrics['merged']} merged pull requests across {metrics['collaborators']} external repositories. "
        "Languages by code size exclude forks and the profile. Focus on Kotlin, competitive programming and open source."
    )
    return svg(
        420 if mobile else 1060,
        y + h,
        "Prabal Verma’s developer overview",
        description,
        body,
    ), description
