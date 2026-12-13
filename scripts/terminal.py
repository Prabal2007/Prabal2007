"""Terminal masthead and individual link artwork for the profile."""

from artwork import (
    AMBER,
    CYAN,
    MONO,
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


def editor():
    """Illustrate the actual set comparison in the CF Rivals practice example."""
    lines = [
        ("val", " mine = ", 'setOf("A", "B", "C")'),
        ("val", " rival = ", 'setOf("B", "C", "D", "E")'),
        ("", "", ""),
        ("val", " next = rival - mine", ""),
        ("", "println(next)", ""),
        ("", "", "// [D, E]"),
    ]
    art = tile(334, 136, "#101525", "#414163", 8)
    for i, (keyword, code, literal) in enumerate(lines, 1):
        art += label(23, 9 + i * 19, i, 13, "#77859d", mono=True, anchor="end")
        art += (
            f'<text x="39" y="{9 + i * 19}" font-size="14" font-family="{MONO}" xml:space="preserve">'
            f'<tspan fill="{VIOLET}">{keyword}</tspan><tspan fill="#e6edf5">{code}</tspan>'
            f'<tspan fill="{CYAN if i == 6 else AMBER}">{literal}</tspan></text>'
        )
    return art


def traces():
    # The moving dash follows the same tracks as the static circuit, even at rest.
    paths = [
        "M496 35l32 32h56l30 30h133",
        "M566 34l17 17h52l29 29h98",
        "M533 111h51l20 20h160",
        "M576 193l23-23h36l22-22h79",
        "M650 193l27-27h82",
        "M553 85h24l28 28h130",
    ]
    art = '<g fill="none" stroke="url(#wire)" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
    for i, path in enumerate(paths):
        art += f'<path d="{path}" opacity=".43"/>'
        if i in (0, 2, 3):
            art += f'<path class="pulse" d="{path}" stroke-dasharray="27 305" style="animation-delay:-{i * 1.6}s"/>'
    art += "</g>"
    for x, y, color in [
        (533, 111, CYAN),
        (553, 85, SKY),
        (635, 170, VIOLET),
        (584, 67, CYAN),
    ]:
        art += f'<circle cx="{x}" cy="{y}" r="8" fill="{color}" filter="url(#glow)" opacity=".52"/>'
        art += f'<circle cx="{x}" cy="{y}" r="3.3" fill="{color}"/>'
    return art


def masthead(mobile):
    w, h = (420, 216) if mobile else (1060, 206)
    body = f"""<defs>{SPECTRUM}
    <linearGradient id="back" x1="0" y1="0" x2="1" y2=".32">
      <stop stop-color="#07333a"/><stop offset=".44" stop-color="#101c2d"/><stop offset="1" stop-color="#231431"/>
    </linearGradient>
    <linearGradient id="wire"><stop stop-color="#4abaca"/><stop offset=".5" stop-color="#32f0ff"/><stop offset="1" stop-color="#b899ff"/></linearGradient>
    <linearGradient id="title-ink"><stop stop-color="#a6fbff"/><stop offset=".48" stop-color="#f4f8ff"/><stop offset="1" stop-color="#dfbdff"/></linearGradient>
    <pattern id="dots" patternUnits="userSpaceOnUse" width="13" height="13"><circle cx="2" cy="2" r=".75" fill="#d5e3f9" opacity=".15"/></pattern>
    <filter id="glow" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="5"/></filter>
    <clipPath id="frame"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11"/></clipPath>
    </defs>
    <style>
      @keyframes cursor{{50%{{opacity:.14}}}}
      @keyframes current{{to{{stroke-dashoffset:-332}}}}
      .pulse{{animation:current 6.5s linear infinite}}
      .cursor{{animation:cursor 1.8s steps(1,end) infinite}}
      @media(prefers-reduced-motion:reduce){{.pulse,.cursor{{animation:none}}}}
    </style>
    <g clip-path="url(#frame)">
    <rect width="{w}" height="{h}" fill="url(#back)"/>
    <rect width="{w}" height="{h}" fill="url(#dots)"/>
    <rect width="{w}" height="36" fill="#161c25"/>
    <path d="M0 36H{w}" stroke="#364052"/>
    """
    for i, color in enumerate(["#fa6a65", "#f9c24b", "#49c991"]):
        body += f'<circle cx="{19 + 17 * i}" cy="18" r="5.25" fill="{color}"/>'
    body += label(75, 23, "Prabal2007 / README.md", 14.5, WHITE, 500, mono=True)
    body += label(
        w - 18,
        23,
        "bash" if mobile else "bash  —  profile",
        14,
        MUTED,
        mono=True,
        anchor="end",
    )
    x = 20 if mobile else 28
    headline = label(
        x,
        90 if mobile else 98,
        "HI, I’M PRABAL",
        35 if mobile else 48,
        "url(#title-ink)",
        800,
        mono=True,
    )
    body += f'<g filter="url(#glow)" opacity=".42">{headline}</g>' + headline
    command_y = 126 if mobile else 137
    body += label(x, command_y, "prabal@github", 18, CYAN, 600, mono=True)
    body += label(x + 145, command_y, "~ $ whoami", 18, MUTED, mono=True)
    body += f'<rect class="cursor" x="{x + 269}" y="{command_y - 14}" width="9" height="17" fill="{CYAN}"/>'
    if mobile:
        body += label(x, 163, "Android developer · Kotlin", 20, WHITE, 600)
        body += label(x, 190, "Competitive programming & open source", 16.5, WHITE, 450)
        body += '<path d="M325 36l28 28h20l26 26h24M358 36l12 12h33l18 18M355 112h34l26 26h8" fill="none" stroke="#62d9ff" opacity=".45" stroke-width="1.5"/><circle cx="355" cy="112" r="3" fill="#64dfef"/>'
    else:
        body += label(
            x,
            176,
            "Android developer  ·  Competitive programming  ·  Open source",
            18.5,
            WHITE,
            500,
        )
        body += traces()
        body += group(710, 53, editor())
    body += "</g>" + tile(w, h, "none", "url(#spectrum)", 11)
    return svg(
        w,
        h,
        "Hi, I’m Prabal Verma",
        "Kotlin Android developer, competitive programmer and open-source contributor.",
        body,
    )


def link_art():
    icons = {
        "portfolio": (
            '<path d="M8 5 2 12l6 7m8-14 6 7-6 7M14 3l-4 18" stroke="#41e4ea" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"/>',
            "Portfolio",
        ),
        "linkedin": (
            '<rect width="23" height="23" rx="4" fill="#4ca8ef"/><circle cx="5.7" cy="6" r="1.9" fill="#0c1625"/><path d="M4 9h3.4v10H4zm5 0h3.1v1.4c1.8-3.1 7.3-2.2 7.3 2.4V19H16v-5.3c0-2.8-3.6-2.9-3.6.1V19H9Z" fill="#0c1625"/>',
            "LinkedIn",
        ),
        "leetcode": (
            '<path d="m15 2-10 10q-2.5 2.5 0 5l3 3q3 3 7 0l2-2" fill="none" stroke="#ffc16c" stroke-width="3" stroke-linecap="round"/><path d="M11 14h10M7 10q5-7 11-1" stroke="#e6eaf2" fill="none" stroke-linecap="round" stroke-width="2.5"/>',
            "LeetCode",
        ),
        "codeforces": (
            '<rect x="1" y="9" width="6" height="12" rx="1.5" fill="#ffcb60"/><rect x="9" y="3" width="6" height="18" rx="1.5" fill="#65a5ef"/><rect x="17" y="6" width="6" height="15" rx="1.5" fill="#f47586"/>',
            "Codeforces",
        ),
    }
    result = {}
    for key, (icon, name) in icons.items():
        body = tile(156, 42, "#121b26", "#364553", 7) + group(14, 9, icon)
        body += label(46, 27, name, 17.5, WHITE, 550)
        result[f"link-{key}.svg"] = svg(156, 42, name, f"Open my {name} page", body)
    return result
