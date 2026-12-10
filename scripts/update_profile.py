"""Build GitHub profile cards from public activity. Uses only the Python standard library."""

import json
import os
import re
import shutil
import sys
import textwrap
import time
from datetime import UTC, date, datetime, timedelta
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "Prabal2007"
CODEFORCES = "PRABAL4117"
LEETCODE = "TLNfLt19Nh"
TODAY = datetime.now(UTC).date()
BASE_FONT = "Segoe UI,Arial,sans-serif"
MONO = "Consolas,DejaVu Sans Mono,monospace"
WHITE = "#f6f6ed"
MUTED = "#c0c9c2"
MINT = "#bcd9bf"
GOLD = "#e1c69b"
SAGE = "#b3cbbc"


def fetch(url, payload=None, *, accept="application/json"):
    headers = {"User-Agent": "Prabal2007-profile/1.0", "Accept": accept}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if urlsplit(url).hostname == "api.github.com" and os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    data = None if payload is None else json.dumps(payload).encode()
    request = Request(url, data=data, headers=headers)
    for attempt in range(2):
        try:
            with urlopen(request, timeout=20) as response:
                return response.read().decode()
        except OSError:
            if attempt:
                raise
            time.sleep(3)


def label(x, y, value, size, color=WHITE, weight=400, *, mono=False, anchor="start"):
    face = MONO if mono else BASE_FONT
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{face}" '
        f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'
    )


def svg(width, height, title, description, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
        f"{body}</svg>\n"
    )


def card_base(accent, shade):
    return f'''<defs><linearGradient id="bg" x2=".96" y2="1" gradientUnits="objectBoundingBox">
        <stop stop-color="{shade}"/><stop offset="1" stop-color="#1c2523"/></linearGradient></defs>
        <rect width="400" height="252" rx="7" fill="url(#bg)"/>
        <rect x=".7" y=".7" width="398.6" height="250.6" rx="6.5" fill="none" stroke="{accent}" stroke-opacity=".38"/>
        <path d="M25 214H375" stroke="{accent}" stroke-opacity=".24"/>'''


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if (
            tag == "td"
            and a.get("data-date")
            and a.get("data-level") in ["0", "1", "2", "3", "4"]
        ):
            self.days[date.fromisoformat(a["data-date"])] = int(a["data-level"])


def github_card():
    calendar = Calendar()
    calendar.feed(
        fetch(f"https://github.com/users/{GITHUB}/contributions", accept="text/html")
    )
    start = TODAY - timedelta(days=(TODAY.weekday() + 1) % 7 + 15 * 7)
    history = [start + timedelta(days=i) for i in range((TODAY - start).days + 1)]
    if any(day not in calendar.days for day in history):
        raise ValueError("Incomplete public contribution calendar")
    active = sum(calendar.days[day] > 0 for day in history)
    colors = ["#34453c", "#466754", "#669173", "#92b296", "#c9ddb7"]

    def calendar_image(mobile):
        width, height = (400, 160) if mobile else (860, 128)
        x0, y0 = (18, 59) if mobile else (374, 16)
        step_x, step_y = (23, 12) if mobile else (29, 14)
        art = f'<rect width="{width}" height="{height}" rx="7" fill="#1e3028"/>'
        art += label(
            18 if mobile else 27,
            28 if mobile else 46,
            "GitHub activity",
            19 if mobile else 28,
            WHITE,
            650,
        )
        art += label(
            18 if mobile else 27,
            47 if mobile else 73,
            f"{active} active days over 16 weeks",
            13 if mobile else 17,
            MINT,
            550,
        )
        art += label(
            width - 17 if mobile else 27,
            28 if mobile else 103,
            TODAY.strftime("%d %b %Y"),
            11 if mobile else 13,
            MUTED,
            mono=True,
            anchor="end" if mobile else "start",
        )
        for i, day in enumerate(history):
            art += f'<rect x="{x0 + i // 7 * step_x}" y="{y0 + i % 7 * step_y}" width="{step_x - 5}" height="{step_y - 3}" rx="2" fill="{colors[calendar.days[day]]}"/>'
        return svg(
            width,
            height,
            "GitHub activity",
            f"{active} active days in the last sixteen weeks of public activity.",
            art,
        )

    return {
        "assets/github.svg": calendar_image(False),
        "assets/github-mobile.svg": calendar_image(True),
    }, {}


def codeforces_card():
    data = json.loads(
        fetch(
            "https://codeforces.com/api/user.rating?"
            + urlencode({"handle": CODEFORCES})
        )
    )
    if data.get("status") != "OK" or not data["result"]:
        raise ValueError("No rated Codeforces contests returned")
    contests = sorted(data["result"], key=lambda c: c["ratingUpdateTimeSeconds"])
    ratings = [int(c["newRating"]) for c in contests]
    shown = ratings[-24:]
    low, high = min(shown), max(shown)
    coords = [
        (
            26 + 348 * i / max(len(shown) - 1, 1),
            174 - 42 * (v - low) / max(high - low, 1),
        )
        for i, v in enumerate(shown)
    ]
    points = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    x, y = coords[-1]
    art = card_base(SAGE, "#213a31")
    art += label(24, 40, "Codeforces", 27, WHITE, 700) + label(
        375, 39, CODEFORCES, 13, SAGE, 650, mono=True, anchor="end"
    )
    art += label(24, 93, f"{ratings[-1]:,}", 42, WHITE, 700) + label(
        24, 114, "RATING", 12, MUTED, 650, mono=True
    )
    art += label(175, 89, f"{max(ratings):,}", 25, SAGE, 700) + label(
        175, 114, "PEAK", 12, MUTED, 650, mono=True
    )
    art += label(283, 89, len(contests), 25, SAGE, 700) + label(
        283, 114, "CONTESTS", 12, MUTED, 650, mono=True
    )
    art += '<path d="M26 150H374 M26 175H374" stroke="#3d5245" stroke-width="1"/>'
    art += f'<polygon points="26,179 {points} {x:.1f},179" fill="#a6c6ae" opacity=".14"/><polyline points="{points}" stroke="{SAGE}" stroke-width="2.7" fill="none" stroke-linejoin="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{GOLD}"/>'
    art += label(25, 199, f"Rating after the last {len(shown)} contests", 14, MUTED)
    art += label(24, 237, "VIEW CONTEST HISTORY", 13, SAGE, 650, mono=True) + label(
        375, 237, TODAY.strftime("%d %b %Y"), 12, MUTED, mono=True, anchor="end"
    )
    return {
        "assets/codeforces.svg": svg(
            400,
            252,
            "Codeforces rating history",
            f"{CODEFORCES}: {ratings[-1]} rating, peak {max(ratings)}, {len(contests)} contests.",
            art,
        )
    }, {}


def leetcode_card():
    query = """query($u:String!,$year:Int!) {
      matchedUser(username:$u) { username userCalendar(year:$year) { totalActiveDays } submitStatsGlobal { acSubmissionNum { difficulty count } } }
      userContestRanking(username:$u) { rating attendedContestsCount }
      recentAcSubmissionList(username:$u,limit:1) { title titleSlug timestamp }
      activeDailyCodingChallengeQuestion { date link question { title difficulty } }
    }"""
    reply = json.loads(
        fetch(
            "https://leetcode.com/graphql/",
            {"query": query, "variables": {"u": LEETCODE, "year": TODAY.year}},
        )
    )
    if reply.get("errors"):
        raise ValueError("LeetCode returned a GraphQL error")
    data = reply["data"]
    user = data["matchedUser"]
    if not user or user["username"].casefold() != LEETCODE.casefold():
        raise ValueError("Public LeetCode handle did not match")
    counts = {
        p["difficulty"]: int(p["count"])
        for p in user["submitStatsGlobal"]["acSubmissionNum"]
    }
    groups = [("Easy", MINT), ("Medium", GOLD), ("Hard", "#daa696")]
    total = counts["All"]
    if min(counts.values()) < 0 or total != sum(counts[k] for k, _ in groups):
        raise ValueError("Incomplete LeetCode difficulty counts")
    art = card_base(GOLD, "#35382f")
    art += label(24, 40, "LeetCode", 27, WHITE, 700) + label(
        375, 39, LEETCODE, 13, GOLD, 650, mono=True, anchor="end"
    )
    art += label(24, 99, f"{total:,}", 46, WHITE, 700) + label(
        25, 122, "PROBLEMS SOLVED", 12, MUTED, 650, mono=True
    )
    contest = data.get("userContestRanking")
    if contest and contest.get("attendedContestsCount"):
        art += label(
            375, 93, f"{contest['rating']:,.0f}", 25, GOLD, 650, anchor="end"
        ) + label(375, 114, "CONTEST RATING", 12, MUTED, 650, mono=True, anchor="end")
    elif user.get("userCalendar"):
        art += label(
            375,
            93,
            user["userCalendar"]["totalActiveDays"],
            25,
            GOLD,
            650,
            anchor="end",
        ) + label(
            375,
            114,
            f"ACTIVE DAYS · {TODAY.year}",
            12,
            MUTED,
            650,
            mono=True,
            anchor="end",
        )
    art += '<rect x="25" y="141" width="350" height="12" rx="4" fill="#536054"/>'
    offset = 25
    for i, (difficulty, color) in enumerate(groups):
        width = 350 * counts[difficulty] / max(total, 1)
        if width:
            art += f'<rect x="{offset:.2f}" y="141" width="{width:.2f}" height="12" fill="{color}"/>'
        offset += width
        x = 25 + 117 * i
        art += label(x, 186, str(counts[difficulty]), 22, color, 700) + label(
            x, 204, difficulty, 13, MUTED
        )
    art += label(24, 237, "VIEW LEETCODE PROFILE", 13, GOLD, 650, mono=True) + label(
        375, 237, TODAY.strftime("%d %b %Y"), 12, MUTED, mono=True, anchor="end"
    )
    daily = data["activeDailyCodingChallengeQuestion"]
    path = daily["link"]
    if not re.fullmatch(r"/problems/[-a-z0-9]+/", path):
        raise ValueError("Unexpected daily challenge URL")
    title = escape(daily["question"]["title"])
    level = escape(daily["question"]["difficulty"])
    day = date.fromisoformat(daily["date"]).strftime("%d %b %Y")
    caption = f'<b>LeetCode daily challenge</b> · <a href="https://leetcode.com{path}">{title}</a> · {level} · {day}'
    accepted = data.get("recentAcSubmissionList")
    if accepted:
        latest = accepted[0]
        slug = latest["titleSlug"]
        if not re.fullmatch(r"[-a-z0-9]+", slug):
            raise ValueError("Unexpected accepted problem URL")
        solved_on = datetime.fromtimestamp(int(latest["timestamp"]), UTC).strftime(
            "%d %b %Y"
        )
        caption = (
            f'<b>My latest accepted problem</b> · <a href="https://leetcode.com/problems/{slug}/">'
            f"{escape(latest['title'])}</a> · {solved_on}<br>\n" + caption
        )
    text = f"{LEETCODE} has solved {total} problems. " + ", ".join(
        f"{counts[k]} {k}" for k, _ in groups
    )
    practice_rows = [("DAILY CHALLENGE", daily["question"]["title"])]
    if accepted:
        practice_rows.insert(0, ("LATEST ACCEPTED", latest["title"]))
    return {
        "assets/leetcode.svg": svg(400, 252, "LeetCode problem solving", text, art),
        "assets/practice.svg": activity_strip("LeetCode activity", practice_rows, GOLD),
    }, {"challenge": caption}


def activity_strip(title, rows, accent):
    height = 14 + 38 * len(rows)
    art = f'<rect x=".6" y=".6" width="758.8" height="{height - 1.2}" rx="12" fill="#1e2e28" stroke="#48564e"/>'
    for i, (tag, value) in enumerate(rows):
        y = 30 + i * 38
        art += label(
            17,
            y,
            textwrap.shorten(tag, width=22, placeholder="…"),
            14,
            accent,
            650,
            mono=True,
        )
        art += label(
            210, y, textwrap.shorten(value, width=53, placeholder="…"), 17, WHITE, 600
        )
    return svg(
        760, height, title, ". ".join(f"{tag}: {value}" for tag, value in rows), art
    )


def merge_timeline(entries, *, mobile=False):
    width = 400 if mobile else 760
    row_height = 66
    height = 67 + row_height * len(entries)
    body = f'<rect x=".6" y=".6" width="{width - 1.2}" height="{height - 1.2}" rx="17" fill="#17252e" stroke="#48616b"/>'
    body += label(20, 36, "Recent merges", 23, WHITE, 700)
    body += label(
        width - 18, 35, "GITHUB ACTIVITY", 12, MINT, 650, mono=True, anchor="end"
    )
    body += f'<path d="M15 51H{width - 15}" stroke="#334853"/>'
    body += f'<path d="M27 68V{height - 27}" stroke="#619c93" stroke-width="2.2"/>'
    for index, (project, title, merged_on) in enumerate(entries):
        y = 80 + row_height * index
        body += f'<path d="M27 {y + 15}q0-8 8-12l7-4" fill="none" stroke="#83c5ae" stroke-width="2.2"/>'
        body += f'<circle cx="27" cy="{y + 15}" r="4" fill="#17252e" stroke="#8dd1b4" stroke-width="2"/>'
        body += f'<circle cx="42" cy="{y - 1}" r="4" fill="#f8d49c"/>'
        body += label(
            56,
            y,
            textwrap.shorten(project, width=25 if mobile else 42, placeholder="…"),
            15,
            MINT,
            650,
        )
        body += label(
            width - 18,
            y,
            merged_on.strftime("%d %b %Y"),
            12,
            MUTED,
            550,
            mono=True,
            anchor="end",
        )
        body += label(
            56,
            y + 24,
            textwrap.shorten(title, width=34 if mobile else 73, placeholder="…"),
            15 if mobile else 16,
            WHITE,
            550,
        )
    description = ". ".join(
        f"{project}, {merged_on.isoformat()}: {title}"
        for project, title, merged_on in entries
    )
    return svg(width, height, "Recent merged pull requests", description, body)


def merged_work():
    params = urlencode(
        {
            "q": f"author:{GITHUB} is:pr is:merged is:public -user:{GITHUB}",
            "sort": "updated",
            "order": "desc",
            "per_page": 50,
        }
    )
    data = json.loads(fetch("https://api.github.com/search/issues?" + params))
    if data.get("incomplete_results") or not data.get("items"):
        raise ValueError("Incomplete public pull request search")
    rows = []
    summaries = []
    recent = sorted(
        data["items"], key=lambda item: item["pull_request"]["merged_at"], reverse=True
    )[:3]
    for item in recent:
        url = item["html_url"]
        match = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)", url)
        if not match:
            raise ValueError("Unexpected pull request URL")
        merged_on = date.fromisoformat(item["pull_request"]["merged_at"][:10])
        project = f"{match[2]} #{match[3]}"
        summaries.append((project, item["title"], merged_on))
        title = escape(item["title"])
        rows.append(
            f'<li><a href="{url}"><span>{escape(project)}</span><time datetime="{merged_on.isoformat()}">{merged_on.strftime("%d %b %Y")}</time><strong>{title}</strong></a></li>'
        )
    return {
        "assets/merged.svg": merge_timeline(summaries),
        "assets/merged-mobile.svg": merge_timeline(summaries, mobile=True),
    }, {"merged": '<ol class="merges">\n' + "\n".join(rows) + "\n</ol>"}


def main():
    assets = {}
    sections = {}
    for name, source in (
        ("github", github_card),
        ("codeforces", codeforces_card),
        ("leetcode", leetcode_card),
        ("merged", merged_work),
    ):
        try:
            images, markup = source()
        except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
            print(
                f"::error::{name} refresh failed ({error}). The last deployment is preserved."
            )
            return 1
        assets.update(images)
        sections.update(markup)
        print(f"Refreshed {name}")

    output = ROOT / "site"
    output.mkdir(exist_ok=True)
    for path, content in assets.items():
        (output / Path(path).name).write_text(content, encoding="utf-8", newline="\n")
    template = ROOT / "portfolio"
    page = (template / "index.html").read_text(encoding="utf-8")

    def problem_inputs(player, selected):
        inputs = []
        for letter in "ABCDE":
            checked = " checked" if letter in selected else ""
            inputs.append(
                f'<label><input type="checkbox" name="{player}" value="{letter}"{checked}><span>{letter}</span></label>'
            )
        return "".join(inputs)

    values = {
        "DATE": TODAY.isoformat(),
        "MERGES": sections["merged"],
        "PRACTICE": sections["challenge"],
        "YOU": problem_inputs("you", "ABC"),
        "RIVAL": problem_inputs("rival", "BCDE"),
    }
    page = re.sub(r"\{\{([A-Z]+)\}\}", lambda token: values[token.group(1)], page)
    (output / "index.html").write_text(page, encoding="utf-8", newline="\n")
    for name in ("portfolio.css", "portfolio.js", "pv.svg"):
        shutil.copyfile(template / name, output / name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
