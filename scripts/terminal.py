"""Responsive profile banner and social link artwork."""

from artwork import CYAN, SKY, SPECTRUM, VIOLET, WHITE, group, label, svg, tile


def circuit():
    """Draw the paths around the monogram, with an optional moving highlight."""
    tracks = [
        "M594 0l39 39h62l27 27h71",
        "M612 83h94l16 16h68",
        "M655 133h56l17-17h64",
        "M604 206l43-43h62l24-24h64",
        "M686 206l49-49h75",
        "M711 0l46 46h63",
        "M880 58h43l32-32h106",
        "M897 78h45l28-28h92",
        "M899 101h161",
        "M894 123h54l27 27h86",
        "M888 145h44l61 61",
        "M873 164h50l42 42",
    ]
    art = '<g fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    for i, path in enumerate(tracks):
        color = CYAN if i < 6 else VIOLET
        art += f'<path d="{path}" stroke="{color}" opacity=".32"/>'
        if i in (0, 2, 5, 7, 9, 11):
            art += f'<path d="{path}" class="signal" stroke="{color}" stroke-dasharray="34 320" style="animation-delay:-{i * 0.7}s"/>'
    art += "</g>"
    for x, y, color in [
        (612, 83, CYAN),
        (655, 133, CYAN),
        (695, 39, SKY),
        (975, 150, VIOLET),
        (970, 50, VIOLET),
    ]:
        art += f'<circle cx="{x}" cy="{y}" r="9" fill="{color}" filter="url(#glow)" opacity=".52"/>'
        art += f'<circle cx="{x}" cy="{y}" r="3.4" fill="{color}"/>'
    return art


def monogram():
    # Match the PV mark in the portfolio sidebar.
    return """
    <g transform="translate(841 103)" stroke="url(#spectrum)">
      <rect x="-66" y="-66" width="132" height="132" rx="24" fill="#091e30" stroke-opacity=".5" transform="rotate(45)"/>
      <rect x="-56" y="-56" width="112" height="112" rx="21" fill="#152039" stroke-width="2" transform="rotate(45)"/>
      <rect x="-49" y="-49" width="98" height="98" rx="15" fill="#111b2e" stroke-opacity=".42" transform="rotate(45)"/>
      <g transform="scale(.235) translate(-254 -252)" stroke="none">
        <path d="M83 346V157h77c48 0 76 26 76 64 0 40-29 66-77 66h-36v59zm40-94h36c24 0 37-12 37-31s-13-30-37-30h-36z" fill="#c3fbff" fill-rule="evenodd"/>
        <path d="M220 157h44l58 135 58-135h44l-84 189h-36z" fill="#cfb8ff"/>
      </g>
    </g>"""


def masthead(mobile, login):
    w, h = (420, 216) if mobile else (1060, 206)
    body = f"""<defs>{SPECTRUM}
    <linearGradient id="back" x1="0" y1="0" x2="1" y2=".32">
      <stop stop-color="#092e37"/><stop offset=".52" stop-color="#101b2c"/><stop offset="1" stop-color="#231735"/>
    </linearGradient>
    <linearGradient id="type"><stop stop-color="#f3feff"/><stop offset=".5" stop-color="#f4f8ff"/><stop offset="1" stop-color="#d9c9ff"/></linearGradient>
    <pattern id="dots" patternUnits="userSpaceOnUse" width="15" height="15"><circle cx="3" cy="3" r=".8" fill="#cce2f6" opacity=".13"/></pattern>
    <filter id="glow" x="-90%" y="-90%" width="280%" height="280%"><feGaussianBlur stdDeviation="5"/></filter>
    <clipPath id="frame"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13"/></clipPath>
    </defs>
    <style>
      @keyframes current{{to{{stroke-dashoffset:-354}}}}
      .signal{{animation:current 5.8s linear infinite}}
      @media(prefers-reduced-motion:reduce){{.signal{{animation:none}}}}
    </style>
    <g clip-path="url(#frame)">
      <rect width="{w}" height="{h}" fill="url(#back)"/>
      <rect width="{w}" height="{h}" fill="url(#dots)"/>
    """
    x = 22 if mobile else 38
    body += label(
        x, 43 if mobile else 50, f"@{login}", 18 if mobile else 21, CYAN, 600, mono=True
    )
    body += label(
        x - 2,
        103 if mobile else 122,
        "Prabal Verma",
        45 if mobile else 64,
        "url(#type)",
        700,
    )
    if mobile:
        body += label(x, 149, "Android developer · Kotlin", 21, WHITE, 600)
        body += label(
            x, 182, "Competitive programming & open source", 17, "#c1d1e0", 450
        )
        body += (
            '<g transform="translate(60 6) scale(.36)">'
            + circuit()
            + monogram()
            + "</g>"
        )
    else:
        body += label(
            x,
            166,
            "Android developer  ·  Competitive programming  ·  Open source",
            19,
            WHITE,
            500,
        )
        body += circuit() + monogram()
    body += "</g>" + tile(w, h, "none", "url(#spectrum)", 13)
    return svg(
        w,
        h,
        "Prabal Verma",
        f"@{login} · Android developer, competitive programmer and open-source contributor.",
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
