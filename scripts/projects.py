"""Linked README cards use compact copy for narrow profile columns."""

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

REPOSITORY = """<path d="M4 16V5a2 2 0 0 1 2-2h13v14H6a2 2 0 0 0 0 4h13v-4M8 7h6M8 10h4"
  stroke="#9eafc2" stroke-width="1.7" fill="none" stroke-linejoin="round"/>"""
MERGE = """<path d="M6 6v12M6 7q0 5 6 5h5" fill="none" stroke="#c494ff" stroke-width="1.9"/>
  <g fill="#101721" stroke="#c494ff" stroke-width="1.9"><circle cx="6" cy="5" r="2.6"/>
  <circle cx="6" cy="19" r="2.6"/><circle cx="18" cy="12" r="2.6"/></g>"""

# Each pair of lines fits the target type size without relying on browser wrapping.
PROJECTS = [
    (
        "rivals",
        "CF Rivals",
        ("Find Codeforces problems your rival", "has solved that you can try next."),
        ("Codeforces", "practice list"),
        "Kotlin",
        VIOLET,
        "Android",
    ),
    (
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
    ),
    (
        "store",
        "Product catalog",
        ("Browse a React storefront backed by", "a paginated Flask API."),
        ("React storefront", "with pagination"),
        "JavaScript",
        AMBER,
        "Flask",
    ),
    (
        "profile",
        "Profile dashboard",
        ("Turn public GitHub, LeetCode and", "Codeforces activity into daily charts."),
        ("Daily coding", "activity charts"),
        "Python",
        SKY,
        "GitHub Actions",
    ),
]
CONTRIBUTIONS = [
    (
        "stocks",
        "StocksApp",
        ("Added ticker search so users can find", "a stock by its symbol."),
        ("Search stocks", "by ticker"),
        "Ticker search",
        VIOLET,
        "PR #22",
    ),
    (
        "traffic",
        "Hack2Skill",
        ("Added vehicle counting to the team’s", "traffic project."),
        ("Count vehicles", "in traffic"),
        "Vehicle counting",
        SKY,
        "PR #1",
    ),
    (
        "jaipur",
        "Jaipur Tourism",
        ("Added live weather so visitors can check", "local conditions before a trip."),
        ("Live local", "weather"),
        "Weather",
        AMBER,
        "PR #3",
    ),
    (
        "pantry",
        "SmartPantry Chef",
        ("Documented software requirements and", "prepared the project presentation."),
        ("Requirements", "and slides"),
        "Documentation",
        CYAN,
        "PR #1",
    ),
]


def project_card(item, contributed, mobile):
    _, name, description, compact, language, color, detail = item
    width, height = (230, 174) if mobile else (514, 155)
    body = f"""<defs>{SPECTRUM}
    <linearGradient id="surface" x1="0" y1="0" x2="1" y2=".4">
      <stop stop-color="#101c26"/><stop offset="1" stop-color="#11141e"/>
    </linearGradient></defs>"""
    body += tile(width, height, "url(#surface)", "url(#spectrum)", 10)
    icon = MERGE if contributed else REPOSITORY
    body += group(15, 13, icon)
    body += f'<path d="M{width - 34} 30l12-12m-11 0h11v11" fill="none" stroke="#9eadc6" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    if mobile:
        body += label(16, 64, name, 20, CYAN, 650)
        body += label(16, 93, compact[0], 18, WHITE)
        body += label(16, 116, compact[1], 18, WHITE)
        body += label(
            16, 151, detail if contributed else language, 16, color, 600, mono=True
        )
    else:
        body += label(48, 34, name, 23, CYAN, 650)
        body += label(20, 69, description[0], 19, WHITE)
        body += label(20, 94, description[1], 19, WHITE)
        body += f'<circle cx="26" cy="128" r="6" fill="{color}"/>'
        body += label(41, 134, language, 17, MUTED, 500)
        body += label(
            width - 20,
            134,
            detail,
            16,
            VIOLET if contributed else MUTED,
            550,
            mono=True,
            anchor="end",
        )
    return svg(width, height, name, " ".join(description), body)


def project_cards():
    result = {}
    for items, contributed in [(PROJECTS, False), (CONTRIBUTIONS, True)]:
        for item in items:
            result[f"repo-{item[0]}.svg"] = project_card(item, contributed, False)
            result[f"repo-{item[0]}-mobile.svg"] = project_card(item, contributed, True)
    return result
