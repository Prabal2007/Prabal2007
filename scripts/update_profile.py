"""Build GitHub profile cards from public activity. Uses only the Python standard library."""

import json
import os
import re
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
WHITE = "#fcf7f1"
MUTED = "#c5c5d9"
MINT = "#8df4cf"
GOLD = "#ffd18a"
VIOLET = "#b7a2ff"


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
        <stop stop-color="{shade}"/><stop offset="1" stop-color="#121627"/></linearGradient></defs>
        <rect width="400" height="252" rx="18" fill="url(#bg)"/>
        <rect x=".7" y=".7" width="398.6" height="250.6" rx="17.5" fill="none" stroke="{accent}" stroke-opacity=".52"/>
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
    colors = ["#272342", "#534483", "#8869c5", "#c899ef", "#ffd2ac"]
    mosaic = []
    for i, day in enumerate(history):
        mosaic.append(
            f'<rect x="{627 + i // 7 * 18}" y="{90 + i % 7 * 15}" width="13" height="11" rx="2.5" fill="{colors[calendar.days[day]]}"/>'
        )
    art = """<defs>
      <linearGradient id="wash" x1="0" x2="1" y1="1" y2="0"><stop stop-color="#101e35"/><stop offset=".53" stop-color="#2c2248"/><stop offset="1" stop-color="#593656"/></linearGradient>
      <linearGradient id="ribbon" x2="1" y2=".15"><stop stop-color="#8499ff"/><stop offset=".55" stop-color="#bc95ff"/><stop offset="1" stop-color="#ffbd91"/></linearGradient>
      <clipPath id="frame"><rect width="960" height="250" rx="22"/></clipPath></defs>
      <style>@keyframes travel{to{stroke-dashoffset:-448}}.trace{animation:travel 12s linear infinite}@media(prefers-reduced-motion:reduce){.trace{animation:none}}</style>
      <g clip-path="url(#frame)"><rect width="960" height="250" fill="url(#wash)"/>"""
    for j in range(9):
        path = f"M{-140 + j * 8} {282 + j * 7} C160 {120 + j * 6},372 {397 + j * 8},538 {171 + j * 5} S743 {46 + j * 6},831 {-80 + j * 6}"
        art += f'<path d="{path}" fill="none" stroke="url(#ribbon)" stroke-opacity=".41" stroke-width="1.3"/>'
        if j == 4:
            art += f'<path class="trace" d="{path}" fill="none" stroke="url(#ribbon)" stroke-width="2.2" stroke-dasharray="28 420" stroke-linecap="round"/>'
    art += '<rect x="599" y="28" width="333" height="194" rx="15" fill="#15162a" stroke="#66537a"/><rect x="41" y="45" width="28" height="3" fill="#ffc391"/>'
    art += label(80, 51, "@PRABAL2007", 16, GOLD, 600, mono=True)
    art += label(37, 126, "Prabal Verma", 64, WHITE, 700)
    art += label(42, 168, "Android developer", 28, MINT, 600)
    art += label(42, 199, "Competitive programming & open source", 21, MUTED)
    art += label(626, 64, "GitHub activity", 22, WHITE, 650)
    art += label(906, 63, "16 WEEKS", 12, VIOLET, 600, mono=True, anchor="end")
    art += "".join(mosaic)
    art += label(626, 209, f"{active} active days", 14, MUTED)
    art += label(
        906, 209, TODAY.strftime("%d %b %Y"), 13, MUTED, mono=True, anchor="end"
    )
    art += "</g>"
    result = svg(
        960,
        250,
        "Prabal Verma | Android developer",
        f"Public GitHub contribution calendar for the last sixteen calendar weeks, including this week. {active} active days.",
        art,
    )
    mobile = '<rect width="400" height="310" rx="18" fill="#211e36"/>'
    mobile += label(24, 33, "@PRABAL2007", 14, GOLD, 650, mono=True)
    mobile += label(22, 82, "Prabal Verma", 49, WHITE, 700)
    mobile += label(24, 112, "Android developer", 22, MINT, 650)
    mobile += label(24, 137, "Competitive programming & open source", 17, MUTED)
    mobile += '<path d="M24 156H376" stroke="#5d5071"/>'
    mobile += label(24, 184, "GitHub activity", 19, WHITE, 650)
    mobile += label(375, 183, "16 WEEKS", 12, VIOLET, 650, mono=True, anchor="end")
    mobile += (
        '<g transform="translate(24 198) scale(1.22 .75) translate(-627 -90)">'
        + "".join(mosaic)
        + "</g>"
    )
    mobile += label(24, 293, f"{active} active days", 14, MUTED)
    mobile += label(
        375, 293, TODAY.strftime("%d %b %Y"), 13, MUTED, mono=True, anchor="end"
    )
    return {
        "assets/github.svg": result,
        "assets/github-mobile.svg": svg(
            400,
            310,
            "Prabal Verma",
            "Android development, competitive programming and sixteen weeks of public GitHub activity.",
            mobile,
        ),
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
    art = card_base(VIOLET, "#322746")
    art += label(24, 40, "Codeforces", 27, WHITE, 700) + label(
        375, 39, CODEFORCES, 13, VIOLET, 650, mono=True, anchor="end"
    )
    art += label(24, 93, f"{ratings[-1]:,}", 42, WHITE, 700) + label(
        24, 114, "RATING", 12, MUTED, 650, mono=True
    )
    art += label(175, 89, f"{max(ratings):,}", 25, VIOLET, 700) + label(
        175, 114, "PEAK", 12, MUTED, 650, mono=True
    )
    art += label(283, 89, len(contests), 25, VIOLET, 700) + label(
        283, 114, "CONTESTS", 12, MUTED, 650, mono=True
    )
    art += '<path d="M26 150H374 M26 175H374" stroke="#524260" stroke-width="1"/>'
    art += f'<polygon points="26,179 {points} {x:.1f},179" fill="#a586df" opacity=".14"/><polyline points="{points}" stroke="{VIOLET}" stroke-width="2.7" fill="none" stroke-linejoin="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{GOLD}"/>'
    art += label(25, 199, f"Rating after the last {len(shown)} contests", 14, MUTED)
    art += label(24, 237, "VIEW CONTEST HISTORY", 13, VIOLET, 650, mono=True) + label(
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
    groups = [("Easy", MINT), ("Medium", GOLD), ("Hard", "#ff9ca8")]
    total = counts["All"]
    if min(counts.values()) < 0 or total != sum(counts[k] for k, _ in groups):
        raise ValueError("Incomplete LeetCode difficulty counts")
    art = card_base(GOLD, "#3a2c33")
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
    art += '<rect x="25" y="141" width="350" height="12" rx="4" fill="#57464f"/>'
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
    art = f'<rect x=".6" y=".6" width="758.8" height="{height - 1.2}" rx="12" fill="#211e31" stroke="#51455f"/>'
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
    page = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prabal Verma · Coding activity</title>
<style>
:root{{color-scheme:dark}}body{{max-width:50rem;margin:auto;padding:2rem 1rem;background:#151323;color:#fcf7f1;font:1rem/1.65 system-ui,sans-serif}}
a{{color:#bca9ff}}h2{{margin:2rem 0 .5rem;font-size:1.3rem}}li{{margin:.4rem 0}}img{{max-width:100%;height:auto}}
.cards{{display:flex;gap:.6rem;flex-wrap:wrap}}.cards a{{flex:1 1 18rem}}.cards img{{width:100%}}
.merges{{list-style:none;padding:0 0 0 1.25rem;margin-left:.5rem;border-left:2px solid #559688}}
.merges li{{position:relative;margin:0 0 .65rem}}.merges li::before{{content:"";position:absolute;left:-1.58rem;top:1.65rem;width:.55rem;height:.55rem;background:#ffd499;border-radius:50%}}
.merges a{{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:.3rem .8rem;color:#a9e8d1;text-decoration:none;border:1px solid #42605b;border-radius:.7rem;background:#1c2b32;padding:.7rem 1rem}}
.merges a:hover,.merges a:focus-visible{{border-color:#9be4cd}}.merges strong{{color:#fcf7f1;width:100%;line-height:1.45;overflow-wrap:anywhere}}.merges time{{font-size:.8rem;color:#c6c7da}}
</style><main><a href="https://github.com/{GITHUB}">← GitHub profile</a><h1>Prabal Verma · Coding activity</h1>
<div class="cards"><a href="https://leetcode.com/u/{LEETCODE}/"><img src="leetcode.svg" alt="LeetCode solving activity"></a>
<a href="https://codeforces.com/profile/{CODEFORCES}"><img src="codeforces.svg" alt="Codeforces rating history"></a></div>
<h2 id="practice">LeetCode practice</h2><p>{sections["challenge"]}</p>
<h2 id="open-source">Merged contributions</h2>{sections["merged"]}
<p>Refreshed {TODAY.isoformat()} (UTC).</p></main></html>"""
    (output / "index.html").write_text(page, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
