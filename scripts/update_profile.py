"""Build GitHub profile cards from public activity. Uses only the Python standard library."""

import json
import os
import re
import shutil
import sys
import textwrap
import time
from datetime import UTC, date, datetime
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from artwork import AMBER, CYAN, MUTED, ROOT, SKY, VIOLET, WHITE, label, svg
from dashboard import Calendar, heatmap, overview
from projects import (
    CONTRIBUTIONS,
    PROJECTS,
    portfolio_cards,
    practice_entries,
    project_cards,
)
from public_metrics import load_metrics
from terminal import link_art, masthead

GITHUB = "Prabal2007"
CODEFORCES = "PRABAL4117"
LEETCODE = "TLNfLt19Nh"
TODAY = datetime.now(UTC).date()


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


def card_base(accent, shade):
    return f'''<defs><linearGradient id="bg" x2=".96" y2="1" gradientUnits="objectBoundingBox">
        <stop stop-color="{shade}"/><stop offset="1" stop-color="#11171f"/></linearGradient></defs>
        <rect width="400" height="252" rx="10" fill="url(#bg)"/>
        <rect x=".7" y=".7" width="398.6" height="250.6" rx="9.5" fill="none" stroke="{accent}" stroke-opacity=".52"/>
        <path d="M25 214H375" stroke="{accent}" stroke-opacity=".24"/>'''


def github_card():
    calendar = Calendar()
    calendar.feed(
        fetch(f"https://github.com/users/{GITHUB}/contributions", accept="text/html")
    )
    history = calendar.history(TODAY)
    metrics = load_metrics(fetch, GITHUB)
    desktop, description = overview(metrics, history)
    mobile, _ = overview(metrics, history, mobile=True)
    images = {
        "terminal.svg": masthead(False, GITHUB),
        "terminal-mobile.svg": masthead(True, GITHUB),
        "overview.svg": desktop,
        "overview-mobile.svg": mobile,
        "github.svg": heatmap(history, False),
        "github-mobile.svg": heatmap(history, True),
        **link_art(),
        **project_cards(),
    }
    merged_cards, sections = merged_work(metrics["pull_requests"])
    images.update(merged_cards)
    return images, {**sections, "overview": escape(description)}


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
    art = card_base(CYAN, "#10242e")
    art += label(24, 40, "Codeforces", 27, WHITE, 700) + label(
        375, 39, CODEFORCES, 13, SKY, 650, mono=True, anchor="end"
    )
    art += label(24, 93, f"{ratings[-1]:,}", 42, WHITE, 700) + label(
        24, 114, "RATING", 12, MUTED, 650, mono=True
    )
    art += label(175, 89, f"{max(ratings):,}", 25, SKY, 700) + label(
        175, 114, "PEAK", 12, MUTED, 650, mono=True
    )
    art += label(283, 89, len(contests), 25, SKY, 700) + label(
        283, 114, "CONTESTS", 12, MUTED, 650, mono=True
    )
    art += '<path d="M26 150H374 M26 175H374" stroke="#2a414f" stroke-width="1"/>'
    art += f'<polygon points="26,179 {points} {x:.1f},179" fill="#3cdef1" opacity=".14"/><polyline points="{points}" stroke="{CYAN}" stroke-width="2.7" fill="none" stroke-linejoin="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{AMBER}"/>'
    art += label(25, 199, f"Rating after the last {len(shown)} contests", 14, MUTED)
    art += label(24, 237, "VIEW CONTEST HISTORY", 13, SKY, 650, mono=True) + label(
        375, 237, TODAY.strftime("%d %b %Y"), 12, MUTED, mono=True, anchor="end"
    )
    return {
        "codeforces.svg": svg(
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
    groups = [("Easy", CYAN), ("Medium", AMBER), ("Hard", "#f59fae")]
    total = counts["All"]
    if min(counts.values()) < 0 or total != sum(counts[k] for k, _ in groups):
        raise ValueError("Incomplete LeetCode difficulty counts")
    art = card_base(AMBER, "#25212c")
    art += label(24, 40, "LeetCode", 27, WHITE, 700) + label(
        375, 39, LEETCODE, 13, AMBER, 650, mono=True, anchor="end"
    )
    art += label(24, 99, f"{total:,}", 46, WHITE, 700) + label(
        25, 122, "PROBLEMS SOLVED", 12, MUTED, 650, mono=True
    )
    contest = data.get("userContestRanking")
    if contest and contest.get("attendedContestsCount"):
        art += label(
            375, 93, f"{contest['rating']:,.0f}", 25, AMBER, 650, anchor="end"
        ) + label(375, 114, "CONTEST RATING", 12, MUTED, 650, mono=True, anchor="end")
    elif user.get("userCalendar"):
        art += label(
            375,
            93,
            user["userCalendar"]["totalActiveDays"],
            25,
            AMBER,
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
    art += '<rect x="25" y="141" width="350" height="12" rx="4" fill="#424351"/>'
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
    art += label(24, 237, "VIEW LEETCODE PROFILE", 13, AMBER, 650, mono=True) + label(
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
        "leetcode.svg": svg(400, 252, "LeetCode problem solving", text, art),
        "practice.svg": activity_strip("LeetCode activity", practice_rows, AMBER),
        "practice-mobile.svg": activity_strip(
            "LeetCode activity", practice_rows, AMBER, mobile=True
        ),
    }, {"challenge": caption}


def activity_strip(title, rows, accent, *, mobile=False):
    width = 420 if mobile else 760
    step = 62 if mobile else 38
    height = 14 + step * len(rows)
    art = f'<rect x=".6" y=".6" width="{width - 1.2}" height="{height - 1.2}" rx="10" fill="#151b23" stroke="#34404c"/>'
    for i, (tag, value) in enumerate(rows):
        y = 30 + i * step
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
            17 if mobile else 210,
            y + 23 if mobile else y,
            textwrap.shorten(value, width=36 if mobile else 53, placeholder="…"),
            17,
            WHITE,
            600,
        )
    return svg(
        width, height, title, ". ".join(f"{tag}: {value}" for tag, value in rows), art
    )


def merge_timeline(entries, *, mobile=False):
    width = 400 if mobile else 760
    row_height = 66
    height = 67 + row_height * len(entries)
    body = f'<rect x=".6" y=".6" width="{width - 1.2}" height="{height - 1.2}" rx="10" fill="#151b23" stroke="#34404c"/>'
    body += label(20, 36, "Recent merges", 23, WHITE, 700)
    body += label(
        width - 18, 35, "GITHUB ACTIVITY", 12, VIOLET, 650, mono=True, anchor="end"
    )
    body += f'<path d="M15 51H{width - 15}" stroke="#303b48"/>'
    body += f'<path d="M27 68V{height - 27}" stroke="#458b99" stroke-width="2.2"/>'
    for index, (project, title, merged_on) in enumerate(entries):
        y = 80 + row_height * index
        body += f'<path d="M27 {y + 15}q0-8 8-12l7-4" fill="none" stroke="#59cddb" stroke-width="2.2"/>'
        body += f'<circle cx="27" cy="{y + 15}" r="4" fill="#151b23" stroke="#4cdfed" stroke-width="2"/>'
        body += f'<circle cx="42" cy="{y - 1}" r="4" fill="#c595ff"/>'
        body += label(
            56,
            y,
            textwrap.shorten(project, width=25 if mobile else 42, placeholder="…"),
            15,
            VIOLET,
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


# Keep a rollback and its earlier changes intelligible in the public timeline.
MERGE_DESCRIPTIONS = {
    "visheshsharma8840-hue/SmartPantry-Chef/pull/1": "Requirements and slide deck",
    "rkbinoymondal/Hack2Skill/pull/5": "Reverted ambulance changes",
    "rkbinoymondal/Hack2Skill/pull/4": "Ambulance UI (later reverted)",
    "rkbinoymondal/Hack2Skill/pull/3": "Route analytics (later reverted)",
}


def merged_work(pull_requests):
    rows = []
    summaries = []
    recent = sorted(
        pull_requests, key=lambda item: item["pull_request"]["merged_at"], reverse=True
    )[:3]
    for item in recent:
        url = item["html_url"]
        match = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)", url)
        if not match:
            raise ValueError("Unexpected pull request URL")
        merged_on = date.fromisoformat(item["pull_request"]["merged_at"][:10])
        project = f"{match[2]} #{match[3]}"
        heading = MERGE_DESCRIPTIONS.get(
            url.removeprefix("https://github.com/"), item["title"]
        )
        summaries.append((project, heading, merged_on))
        title = escape(heading)
        rows.append(
            f'<li><a href="{url}"><span>{escape(project)}</span><time datetime="{merged_on.isoformat()}">{merged_on.strftime("%d %b %Y")}</time><strong>{title}</strong></a></li>'
        )
    return {
        "merged.svg": merge_timeline(summaries),
        "merged-mobile.svg": merge_timeline(summaries, mobile=True),
    }, {"merged": '<ol class="merges">\n' + "\n".join(rows) + "\n</ol>"}


def main():
    assets = {}
    sections = {}
    for name, source in (
        ("github", github_card),
        ("codeforces", codeforces_card),
        ("leetcode", leetcode_card),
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
        "WEB": portfolio_cards(PROJECTS[2:]),
        "EXERCISES": practice_entries(),
        "CONTRIBUTIONS": portfolio_cards(CONTRIBUTIONS),
        "OVERVIEW": sections["overview"],
        "MERGES": sections["merged"],
        "PRACTICE": sections["challenge"],
        "YOU": problem_inputs("you", "ABC"),
        "RIVAL": problem_inputs("rival", "BCDE"),
    }
    page = re.sub(r"\{\{([A-Z]+)\}\}", lambda token: values[token.group(1)], page)
    (output / "index.html").write_text(page, encoding="utf-8", newline="\n")
    for name in ("portfolio.css", "portfolio.js", "pv.svg"):
        shutil.copyfile(template / name, output / name)
    for folder in ("showcase", "skills"):
        shutil.copytree(ROOT / "assets" / folder, output / folder, dirs_exist_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
