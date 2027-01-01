"""Curated public work. Every card links to the corresponding source or change."""

from dataclasses import dataclass
from html import escape

from artwork import (
    AMBER,
    CYAN,
    MUTED,
    SKY,
    SPECTRUM,
    VIOLET,
    WHITE,
    group,
    label,
    svg,
    tile,
)


@dataclass(frozen=True)
class Work:
    key: str
    name: str
    lines: tuple[str, str]
    compact: tuple[str, str]
    stack: str
    accent: str
    detail: str
    links: tuple[tuple[str, str], ...]


PROJECTS = [
    Work(
        "rivals",
        "CF Rivals",
        ("Find Codeforces problems your rival", "has solved that you can try next."),
        ("Codeforces", "practice list"),
        "Kotlin",
        VIOLET,
        "Android",
        (("Source", "Prabal2007/CF-RIVALS"),),
    ),
    Work(
        "focus",
        "FocusSpace",
        (
            "Run a one-minute focus session with a",
            "pulsing countdown and a finish screen.",
        ),
        ("One-minute", "focus timer"),
        "Kotlin",
        VIOLET,
        "Android",
        (("Source", "Prabal2007/FocusSpace_App"),),
    ),
    Work(
        "patchroute",
        "PatchRoute",
        (
            "Find the likely source of a generated",
            "GitHub file from clues in its header.",
        ),
        ("Generated files", "and their sources"),
        "React + Flask",
        CYAN,
        "Developer tools",
        (
            ("Repository", "Prabal2007/PatchRoute"),
            ("Source lookup", "Prabal2007/PatchRoute/blob/main/analyzer.py"),
            ("Tests", "Prabal2007/PatchRoute/blob/main/tests/test_routes.py"),
        ),
    ),
    Work(
        "study",
        "sis-dashboard",
        ("I paired a Pomodoro timer with", "flashcards for study sessions."),
        ("Pomodoro timer", "and flashcards"),
        "Next.js",
        SKY,
        "Study tools",
        (
            (
                "Timer and flashcards",
                "Prabal2007/sis-dashboard/blob/main/src/app/study-lounge/page.jsx",
            ),
        ),
    ),
]

CONTRIBUTIONS = [
    Work(
        "camera",
        "Traffic-Analysist",
        (
            "I connected a CameraX preview to ONNX",
            "models in an Android traffic prototype.",
        ),
        ("CameraX and", "ONNX models"),
        "Kotlin",
        SKY,
        "Commit",
        (
            (
                "Android prototype",
                "rkbinoymondal/Traffic-Analysist/commit/d974c3dd1494c0a2524cd7f7e86a1d20c10eb193",
            ),
        ),
    ),
    Work(
        "traffic",
        "Hack2Skill",
        (
            "I added vehicle counts, traffic charts",
            "and a map with searchable hotspots.",
        ),
        ("Vehicle counts", "and map search"),
        "Android",
        VIOLET,
        "PR #2",
        (
            ("Map and charts · #2", "rkbinoymondal/Hack2Skill/pull/2"),
            ("Vehicle counts · #1", "rkbinoymondal/Hack2Skill/pull/1"),
        ),
    ),
    Work(
        "stocks",
        "StocksApp",
        (
            "Users can now search by ticker and",
            "swipe down to refresh their quotes.",
        ),
        ("Ticker search", "and pull to refresh"),
        "Kotlin",
        VIOLET,
        "PR #22",
        (("Search and refresh · #22", "iiitl/StocksApp/pull/22"),),
    ),
    Work(
        "jaipur",
        "Jaipur-Tourism-Site",
        (
            "I connected custom trip bookings to",
            "email confirmations and added weather.",
        ),
        ("Trip bookings", "and live weather"),
        "React + Spring Boot",
        AMBER,
        "PR #7",
        (
            ("Bookings · #7", "aeev07/Jaipur-Tourism-Site/pull/7"),
            ("Weather · #3", "aeev07/Jaipur-Tourism-Site/pull/3"),
        ),
    ),
    Work(
        "prism",
        "Prism-Games",
        ("I built Speed Typer, a timed word game", "that scores each correct entry."),
        ("Speed Typer", "word game"),
        "React",
        CYAN,
        "Commit",
        (
            (
                "Speed Typer",
                "parasmgautam18/Prism-Games/commit/b09364ed1b0ebcdce2f340040bd087e7a915dae3",
            ),
        ),
    ),
    Work(
        "camaz",
        "Camaztoz",
        (
            "I implemented turn tracking and win",
            "and draw detection for tic-tac-toe.",
        ),
        ("Tic-tac-toe", "game logic"),
        "Android + Kotlin",
        SKY,
        "Commit",
        (
            (
                "Tic-tac-toe",
                "aeev07/Camaztoz/commit/87f5405d3531427343d9581cbff302c2ef6b9d82",
            ),
        ),
    ),
    Work(
        "pantry",
        "SmartPantry-Chef",
        (
            "I documented the software requirements",
            "and prepared the presentation deck.",
        ),
        ("Requirements", "and slides"),
        "Documentation",
        SKY,
        "PR #1",
        (
            (
                "Requirements and slides · #1",
                "visheshsharma8840-hue/SmartPantry-Chef/pull/1",
            ),
        ),
    ),
]

# Individual line illustrations use the same 24-unit canvas in both layouts.
ICONS = {
    "patchroute": '<circle cx="6" cy="5" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M6 8v5a6 6 0 0 0 6 6h3M12 5h7v7m0-7-9 9"/>',
    "rivals": '<path d="M4 20v-6h4v6zm6 0V4h4v16zm6 0V9h4v11z"/>',
    "focus": '<circle cx="12" cy="14" r="8"/><path d="M10 2h4m-2 4V2m6 6 2-2m-8 4v4l3 2"/>',
    "solution": '<path d="M3 4h18v16H3zM3 9h18M9 9v11m6-11v11M3 14h18"/>',
    "study": '<path d="M6 4 3 5l3 15 3-1M9 4l11-1 1 15-11 1zM12 9l5-.5M12 13l4-.4"/>',
    "camera": '<path d="M3 8V4h5m8 0h5v4M3 16v4h5m8 0h5v-4"/><circle cx="12" cy="12" r="5"/>',
    "traffic": '<path d="m3 7 6-3 6 3 6-3v13l-6 3-6-3-6 3zM9 4v13m6-10v13"/>',
    "stocks": '<path d="M3 3v17h18M6 14l5-6 4 3 6-7m-5 0h5v5"/>',
    "jaipur": '<path d="M20 10q0 5-8 12Q4 15 4 10a8 8 0 1 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "prism": '<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M6 9h.2m3.8 0h.2m3.8 0h.2m3.8 0h.2M6 12h.2m3.8 0h.2m3.8 0h.2m3.8 0h.2M8 15h8"/>',
    "camaz": '<path d="M8 3v18m8-18v18M3 8h18M3 16h18M3 3l3 3m0-3L3 6"/><circle cx="12" cy="12" r="2.1"/>',
    "grid": '<circle cx="5" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 5h10a3.5 3.5 0 0 1 0 7H7a3.5 3.5 0 0 0 0 7h10"/>',
    "voting": '<path d="m8 7 3 3 5-6M6 12H4l-2 4v5h20v-5l-2-4h-2M2 16h20M8 13h8"/>',
    "pantry": '<path d="M5 2h9l5 5v14H5zM14 2v6h5M9 12h6m-6 4h4"/>',
}


def icon(item):
    return f'<g stroke="{item.accent}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round">{ICONS[item.key]}</g>'


def project_card(item, mobile):
    wide = item.key == "pantry"
    width, height = (230, 174) if mobile else (514, 155)
    if wide:
        width, height = (420, 130) if mobile else (1050, 114)
    body = f"""<defs>{SPECTRUM}
    <linearGradient id="surface" x2="1" y2=".5">
      <stop stop-color="#101c26"/><stop offset="1" stop-color="#11141e"/>
    </linearGradient></defs>"""
    body += tile(width, height, "url(#surface)", "url(#spectrum)", 11)
    body += f'<path d="M{width - 34} 30l12-12m-11 0h11v11" fill="none" stroke="#9eadc6" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    body += group(16, 14, icon(item))
    if wide:
        body += label(53, 34, item.name, 21 if mobile else 23, CYAN, 650)
        if mobile:
            body += label(18, 62, item.lines[0], 16)
            body += label(18, 83, item.lines[1], 16)
        else:
            body += label(20, 65, " ".join(item.lines), 19)
        body += label(18, height - 18, item.stack, 16, item.accent, 550)
        body += label(
            width - 20,
            height - 18,
            item.detail,
            16,
            VIOLET,
            600,
            mono=True,
            anchor="end",
        )
    elif mobile:
        size = 17 if len(item.name) > 17 else 20
        body += label(15, 66, item.name, size, CYAN, 650)
        body += label(15, 95, item.compact[0], 18)
        body += label(15, 118, item.compact[1], 18)
        body += label(15, 151, item.stack, 15, item.accent, 600, mono=True)
    else:
        body += label(52, 34, item.name, 23, CYAN, 650)
        body += label(20, 69, item.lines[0], 19, WHITE)
        body += label(20, 94, item.lines[1], 19, WHITE)
        body += f'<circle cx="26" cy="128" r="6" fill="{item.accent}"/>'
        body += label(41, 134, item.stack, 17, MUTED, 500)
        body += label(
            width - 20,
            134,
            item.detail,
            16,
            VIOLET if item in CONTRIBUTIONS else MUTED,
            550,
            mono=True,
            anchor="end",
        )
    return svg(width, height, item.name, " ".join(item.lines), body)


@dataclass(frozen=True)
class Exercise:
    key: str
    name: str
    stack: str
    lines: tuple[str, str]
    accent: str
    links: tuple[tuple[str, str], ...]


EXERCISES = [
    Exercise(
        "solution",
        "Solution-Tech-Project",
        "React + Flask",
        ("Sort a React grid by price and load", "one page at a time from a Flask API."),
        CYAN,
        (
            (
                "React grid",
                "Prabal2007/Solution-Tech-Project/blob/main/Frontend/src/components/grid.jsx",
            ),
            ("Flask API", "Prabal2007/Solution-Tech-Project/blob/main/Backend/app.py"),
        ),
    ),
    Exercise(
        "grid",
        "optimization-wars",
        "Python",
        ("Track visited cells with a set during", "a breadth-first search of a grid."),
        AMBER,
        (
            (
                "View change",
                "parasmgautam18/optimization-wars/commit/6dd51503762e42751489ef2e78270df5a7c259aa",
            ),
        ),
    ),
    Exercise(
        "voting",
        "web3-activity-1",
        "Solidity",
        ("Register candidates and count votes", "in a Solidity smart contract."),
        VIOLET,
        (("View PR #44", "Kaustubh-1-7/web3-activity-1/pull/44"),),
    ),
]


def practice_card(item, mobile):
    width, height = (420, 115) if mobile else (1050, 94)
    accent = item.accent
    body = tile(width, height, "#111923", "#303d50", 12)
    size, x, y = (44, 15, 13) if mobile else (58, 18, 18)
    body += f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="11" fill="{accent}" fill-opacity=".10" stroke="{accent}" stroke-opacity=".28"/>'
    scale = 1.12 if mobile else 1.45
    offset = (size - 24 * scale) / 2
    body += group(
        x + offset, y + offset, f'<g transform="scale({scale})">{icon(item)}</g>'
    )
    body += label(
        72 if mobile else 96,
        31 if mobile else 38,
        item.name,
        19 if mobile else 23,
        WHITE,
        650,
    )
    if mobile:
        body += label(72, 52, item.stack, 14, accent, 550, mono=True)
        for i, line in enumerate(item.lines):
            body += label(17, 79 + i * 21, line, 16, "#c9d5e3")
    else:
        body += label(96, 68, " ".join(item.lines), 18, "#c9d5e3")
        w = len(item.stack) * 10 + 26
        body += f'<rect x="{width - w - 67}" y="30" width="{w}" height="34" rx="8" fill="{accent}" fill-opacity=".08" stroke="{accent}" stroke-opacity=".3"/>'
        body += label(
            width - 67 - w / 2,
            53,
            item.stack,
            16,
            accent,
            600,
            mono=True,
            anchor="middle",
        )
    body += f'<path d="M{width - 38} {36 if mobile else 54}l14-14m-13 0h13v13" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(width, height, item.name, " ".join(item.lines), body)


def practice_entries():
    rows = []
    for item in EXERCISES:
        links = "".join(
            f'<a href="https://github.com/{escape(url)}">{escape(title)} ↗</a>'
            for title, url in item.links
        )
        rows.append(f"""<article class="exercise" style="--accent:{item.accent}">
          <svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true">{icon(item)}</svg>
          <div><h3>{escape(item.name)}</h3><span>{escape(item.stack)}</span>
          <p>{escape(" ".join(item.lines))}</p></div>
          <div class="exercise-links">{links}</div>
        </article>""")
    return "\n".join(rows)


def project_cards():
    return {
        f"repo-{item.key}{suffix}.svg": (
            practice_card if isinstance(item, Exercise) else project_card
        )(item, bool(suffix))
        for item in PROJECTS + CONTRIBUTIONS + EXERCISES
        for suffix in ("", "-mobile")
    }


def portfolio_cards(items):
    cards = []
    for item in items:
        kind = "commit" if item.detail == "Commit" else "merged"
        credit = {"commit": "Direct commit", "merged": "Merged PR"}[kind]
        if item in PROJECTS:
            kind, credit = "project", item.detail
        links = "".join(
            f'<a href="https://github.com/{escape(path)}">{escape(text)} ↗</a>'
            for text, path in item.links
        )
        cards.append(f"""<article class="work-card" data-kind="{kind}" style="--accent:{item.accent}">
          <div class="credit"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">{icon(item)}</svg>{credit}</div>
          <h3>{escape(item.name)}</h3>
          <p>{escape(" ".join(item.lines))}</p>
          <span>{escape(item.stack)}</span>
          <div class="work-links">{links}</div>
        </article>""")
    return "\n".join(cards)
