"""Draws every picture in the profile README from real GitHub data.

  python scripts/build.py --fetch   get fresh data from GitHub, then draw (needs GITHUB_TOKEN)
  python scripts/build.py           redraw from the saved scripts/data.json

Standard library only. Edit STACK and PROJECTS below to change the content.
"""
import base64, datetime as dt, json, os, sys, urllib.request
from collections import Counter
from html import escape
from pathlib import Path

USER = "dhruvvsood"
ROLE = "Full-stack web, mobile and AI engineer"
HERE = Path(__file__).parent
OUT = HERE.parent / "assets"

STACK = {
    "stack-frontend": ("Web and mobile", ["TypeScript", "JavaScript", "React", "Next.js", "Tailwind", "Astro",
                                          "React Native", "Expo", "HTML", "CSS", "Socket.IO", "Figma"]),
    "stack-backend": ("Backend, data and AI", ["Java", "Spring Boot", "Node.js", "Express", "PostgreSQL", "MongoDB",
                                               "Redis", "Docker", "OpenAI", "MCP", "LangChain", "LangGraph"]),
}

PROJECTS = {
    "tsunagu": ("Tsunagu", ["An AI agent for Gmail and Google Calendar.", "Nothing is sent without your approval."],
                "Next.js, OpenAI Agents SDK, MCP, Postgres"),
    "code-snippet": ("Code Snippet", ["A pocket library for code, with highlighting", "and favourites. Works fully offline."],
                     "React Native, Expo Router, SQLite"),
    "ledgerly": ("Ledgerly", ["A digital wallet backend built on a ledger.", "In progress, starting with sign-up and auth."],
                 "Java, Spring Boot, PostgreSQL, Flyway"),
    "jigjam": ("Jigjam", ["Turn a photo into a jigsaw friends solve live.", "In progress: landing page built, game next."],
               "Next.js, Express, Socket.IO, Drizzle"),
}

THEMES = {
    "dark": dict(ink="#fafafa", soft="#a3a3a3", line="#2b2f36", panel="#0d0f13", blue="#1570ef", pale="#8ec5ff",
                 top=["#20252d", "#175cd3", "#2e84f7", "#62a8ff", "#b5d9ff"],
                 front=["#171b21", "#103f93", "#1a59bd", "#2c74dd", "#5b9df0"],
                 side=["#12151a", "#0c2f6e", "#134390", "#1c58b0", "#3f7fd0"], on="#ffffff"),
    "light": dict(ink="#0a0a0a", soft="#57606a", line="#d5dae1", panel="#f8fafc", blue="#1570ef", pale="#175cd3",
                  top=["#e9edf2", "#a9d0ff", "#6aacfc", "#2e84f7", "#175cd3"],
                  front=["#d9dfe7", "#83b6f3", "#4a90e8", "#1b69d6", "#1049a8"],
                  side=["#cbd3dd", "#6ba0e0", "#3a7bd0", "#1558b8", "#0c3a88"], on="#ffffff"),
}

FONT = base64.b64encode((HERE / "font.woff2").read_bytes()).decode()
ICONS = json.loads((HERE / "icons.json").read_text())


# ---------- data ----------
def fetch():
    q = """query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name primaryLanguage{name}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": q, "variables": {"u": USER}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": USER})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors") or not (res.get("data") or {}).get("user"):
        sys.exit(f"GitHub returned an error, keeping the old pictures: {res.get('errors')}")
    u = res["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    levels = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    return {
        "total": cal["totalContributions"],
        "days": [[d["date"], d["contributionCount"], levels.index(d["contributionLevel"])]
                 for w in cal["weeks"] for d in w["contributionDays"]],
        "languages": dict(Counter(r["primaryLanguage"]["name"] for r in u["repositories"]["nodes"]
                                  if r["primaryLanguage"] and r["name"] != USER).most_common()),
    }


# ---------- drawing helpers ----------
def svg(w, h, body, t, css="", label=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<style>@font-face{{font-family:J;src:url(data:font/woff2;base64,{FONT}) format("woff2");font-weight:200 800}}
text{{font-family:J,"Segoe UI",system-ui,sans-serif;fill:{t['ink']};font-size:16px;font-weight:500}}.s{{fill:{t['soft']}}}
.b{{font-weight:700}}{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
{body}</svg>"""


def text(x, y, s, cls="", size=None, anchor=None, extra=""):
    return (f'<text x="{x}" y="{y}"' + (f' class="{cls}"' if cls else "") + (f' font-size="{size}" style="font-size:{size}px"' if size else "")
            + (f' text-anchor="{anchor}"' if anchor else "") + f' {extra}>{escape(str(s))}</text>')


# ---------- hero: the year as a landscape, one block per day ----------
def hero(data, t):
    W, H = 846, 400
    wx, wy, dx, dy = 13.9, -3.5, 8.0, 5.2        # week axis and weekday axis on screen
    x0, y0 = 22, 330
    days = [(dt.date.fromisoformat(a), n, l) for a, n, l in data["days"]]
    start = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)
    peak = max((n for _, n, _ in days), default=1) or 1
    cells = [((d - start).days // 7, (d.weekday() + 1) % 7, n, l) for d, n, l in days]
    out = []
    for w, k, n, l in sorted(cells, key=lambda c: (-c[0], c[1])):
        px, py = x0 + w * wx + k * dx, y0 + w * wy + k * dy
        h = 3 if n == 0 else 10 + 78 * (n / peak) ** 0.7
        ax, ay, bx, by = wx * .86, wy * .86, dx * .84, dy * .84
        delay = f"{w * .028 + k * .02:.2f}s"
        an = f' style="animation-delay:{delay}"'
        u, v = (' class="u"' + an, f' class="v" style="--h:{h:.1f}px;animation-delay:{delay}"') if n else ("", "")
        # side faces live in sheared space so they can grow straight up from the ground
        out.append(
            f'<g transform="translate({px:.1f} {py:.1f})">'
            f'<g transform="matrix({bx:.2f} {by:.2f} 0 1 0 0)"><path{u} d="M0 0H1V{-h:.1f}H0Z" fill="{t["side"][l]}"/></g>'
            f'<g transform="matrix({ax:.2f} {ay:.2f} 0 1 {bx:.2f} {by:.2f})"><path{u} d="M0 0H1V{-h:.1f}H0Z" fill="{t["front"][l]}"/></g>'
            f'<path{v} d="M0 {-h:.1f}l{ax:.2f} {ay:.2f} {bx:.2f} {by:.2f} {-ax:.2f} {-ay:.2f}Z" fill="{t["top"][l]}"/></g>')
    css = """.n{font-weight:800;letter-spacing:-3px}.u{animation:u .7s cubic-bezier(.2,.9,.25,1.15) backwards}.v{animation:v .7s cubic-bezier(.2,.9,.25,1.15) backwards}
@keyframes u{from{transform:scaleY(0)}}@keyframes v{from{transform:translateY(var(--h))}}"""
    body = (text(0, 84, "Dhruv Sood", "n", 78)
            + text(2, 124, ROLE, "s", 25) + "".join(out)
            + text(844, 336, f'{data["total"]} contributions in the last year', "b", 23, "end")
            + text(844, 366, "Each block is a day. Taller means busier.", "s", 19, "end"))
    return svg(W, H, body, t, css, f"Dhruv Sood, {ROLE}. {data['total']} contributions in the last year, drawn as a 3D landscape.")


# ---------- 410px cards ----------
CW = 410


def frame(h, t):
    return f'<rect x=".75" y=".75" width="{CW - 1.5}" height="{h - 1.5}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.5"/>'


def rhythm(data, t):
    days = [(dt.date.fromisoformat(a), n) for a, n, _ in data["days"]]
    last = days[-1][0]
    months = []
    y, m = last.year, last.month
    for _ in range(12):
        months.insert(0, (y, m))
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    sums = [sum(n for d, n in days if (d.year, d.month) == k) for k in months]
    active = sum(n > 0 for _, n in days)
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    top = max(days, key=lambda d: d[1])
    H, base, full = 300, 222, 112
    hi = max(sums) or 1
    b = [frame(H, t), text(24, 40, "Contributions by month", "b", 19)]
    for i, ((yy, mm), s) in enumerate(zip(months, sums)):
        x, h = 24 + i * 30.6, max(2, full * s / hi)
        b.append(f'<rect class="g" style="animation-delay:{i * .06:.2f}s" x="{x:.1f}" y="{base - h:.1f}" width="22" height="{h:.1f}" rx="3" fill="{t["blue"]}"/>')
        b.append(text(f"{x + 11:.1f}", f"{base - h - 7:.1f}", s, size=13, anchor="middle"))
        b.append(text(f"{x + 11:.1f}", base + 19, dt.date(yy, mm, 1).strftime("%b"), "s", 12.5, "middle"))
    b.append(text(24, 274, f"{active} active days, longest streak {best}, busiest {top[0].day} {top[0]:%b} ({top[1]})", "s", 14.5))
    css = f".g{{transform-origin:0 {base}px;animation:g .7s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes g{{from{{transform:scaleY(0)}}}}"
    return svg(CW, H, "".join(b), t, css, "Contributions by month: " + ", ".join(
        f"{dt.date(a, c, 1):%b} {s}" for (a, c), s in zip(months, sums)) + f". {active} active days, longest streak {best} days.")


def languages(data, t):
    items = list(data["languages"].items())[:6]
    H, hi = 300, max([n for _, n in items] or [1])
    b = [frame(H, t), text(24, 40, "Main language of my repos", "b", 19)]
    for i, (name, n) in enumerate(items):
        y = 64 + i * 37
        w = 220 * n / hi
        b.append(text(24, y + 17, name, size=15.5))
        b.append(f'<rect class="r" style="animation-delay:{i * .08:.2f}s" x="126" y="{y + 2}" width="{w:.1f}" height="20" rx="3" fill="{t["blue"]}"/>')
        b.append(text(f"{126 + w + 9:.1f}", y + 17, n, "b", 15))
    css = ".r{transform-origin:126px 0;animation:r .7s cubic-bezier(.2,.8,.2,1) backwards}@keyframes r{from{transform:scaleX(0)}}"
    return svg(CW, H, "".join(b), t, css, "Public repos by main language: " + ", ".join(f"{k} {v}" for k, v in items))


def stack(key, t):
    title, items = STACK[key]
    b, css = [frame(262, t), text(24, 40, title, "b", 19)], \
        f"@keyframes k{{0%,9%,100%{{fill:{t['ink']}}}3%,6%{{fill:{t['blue']}}}}}.i{{fill:{t['ink']};animation:k {len(items) * .9:.1f}s linear infinite}}"
    for i, name in enumerate(items):
        x, y = (24, 148, 278)[i % 3], 68 + (i // 3) * 46
        b.append(f'<path class="i" style="animation-delay:{i * .9:.1f}s" transform="translate({x} {y}) scale(.92)" d="{ICONS[name]}"/>')
        b.append(text(x + 30, y + 16, name, size=14.5))
    return svg(CW, 262, "".join(b), t, css, f"{title}: {', '.join(items)}")


# ---------- project motifs (each shows what the project does) ----------
def m_tsunagu(t):
    css = f""".ty{{clip-path:inset(-9px 0 -9px 0);animation:ty 9s steps(34) infinite}}@keyframes ty{{0%,4%{{clip-path:inset(-9px 100% -9px 0)}}30%,100%{{clip-path:inset(-9px 0 -9px 0)}}}}
.ln{{stroke-dasharray:1;animation:ln 9s ease-in-out infinite}}@keyframes ln{{0%,33%{{stroke-dashoffset:1}}45%,100%{{stroke-dashoffset:0}}}}
.po{{animation:po 9s ease-out infinite}}@keyframes po{{0%,43%{{opacity:.25}}49%,100%{{opacity:1}}}}"""
    b = (f'<rect x="24" y="24" width="362" height="40" rx="20" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>'
         + f'<g class="ty">{text(44, 50, "Reply to Priya, set up a call Thursday", size=16)}</g>'
         + f'<path class="ln" pathLength="1" d="M205 64V82H115V96" fill="none" stroke="{t["blue"]}" stroke-width="2"/>'
         + f'<path class="ln" pathLength="1" d="M205 64V82H295V96" fill="none" stroke="{t["blue"]}" stroke-width="2"/>'
         + f'<g class="po"><rect x="40" y="96" width="150" height="40" rx="8" fill="{t["blue"]}"/>'
           f'<path d="M56 108h22v16H56zM56 109l11 8 11-8" fill="none" stroke="{t["on"]}" stroke-width="1.8" stroke-linejoin="round"/>'
         + f'<text x="90" y="122" style="fill:{t["on"]};font-size:15px">Draft ready</text>'
         + f'<rect x="220" y="96" width="150" height="40" rx="8" fill="{t["blue"]}"/>'
           f'<path d="M236 109h20v16h-20zM236 114h20M241 106v5M251 106v5" fill="none" stroke="{t["on"]}" stroke-width="1.8" stroke-linejoin="round"/>'
         + f'<text x="268" y="122" style="fill:{t["on"]};font-size:15px">Slot found</text></g>')
    return b, css


def m_code(t):
    css = f""".w{{animation:w 8s cubic-bezier(.2,.8,.2,1) infinite}}@keyframes w{{0%,3%{{transform:scaleX(0)}}14%,100%{{transform:none}}}}
.st{{animation:st 8s ease-out infinite;transform-origin:344px 50px}}@keyframes st{{0%,50%{{fill:transparent;transform:none}}55%{{fill:{t['blue']};transform:scale(1.3)}}60%,100%{{fill:{t['blue']};transform:none}}}}"""
    rows = [(0, [(44, "pale"), (70, "ink")]), (1, [(60, "soft"), (34, "blue"), (80, "soft")]),
            (1, [(38, "pale"), (112, "ink")]), (2, [(90, "blue"), (46, "soft")]), (0, [(22, "ink")])]
    b = f'<path d="M50 140V34a14 14 0 0 1 14-14H346a14 14 0 0 1 14 14V140" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>'
    n = 0
    for r, (ind, parts) in enumerate(rows):
        x = 74 + ind * 20
        for w, c in parts:
            b += f'<rect class="w" style="animation-delay:{n * .16:.2f}s;transform-origin:{x}px 0" x="{x}" y="{40 + r * 20}" width="{w}" height="9" rx="4.5" fill="{t[c]}"/>'
            x += w + 9
            n += 1
    b += f'<path class="st" d="M344 38l3.7 7.8 8.5 1.1-6.2 5.9 1.6 8.5-7.6-4.2-7.6 4.2 1.6-8.5-6.2-5.9 8.5-1.1z" transform="translate(-14 0)" fill="{t["blue"]}" stroke="{t["blue"]}" stroke-width="1.6" stroke-linejoin="round"/>'
    return b, css


def m_ledger(t):
    css = """.e{animation:e 9s cubic-bezier(.2,.8,.2,1) infinite}.f{animation:f 9s cubic-bezier(.2,.8,.2,1) infinite}.z{animation:z 9s ease-out infinite}
@keyframes e{0%,2%{transform:translateX(-30px);opacity:0}9%,100%{transform:none;opacity:1}}@keyframes f{0%,2%{transform:translateX(30px);opacity:0}9%,100%{transform:none;opacity:1}}@keyframes z{0%,40%{opacity:0}46%,100%{opacity:1}}"""
    b = text(64, 38, "Debit", "s", 15) + text(346, 38, "Credit", "s", 15, "end")
    b += f'<path d="M50 48H360M205 24V112M50 112H360" stroke="{t["line"]}" stroke-width="1.5"/>'
    for i, v in enumerate(["500.00", "1,250.00"]):
        y = 73 + i * 26
        b += f'<g class="e" style="animation-delay:{i * 1.5}s">{text(64, y, v, size=17)}</g><g class="f" style="animation-delay:{i * 1.5}s">{text(346, y, v, size=17, anchor="end")}</g>'
    b += f'<g class="z"><rect x="138" y="122" width="134" height="26" rx="6" fill="{t["blue"]}"/><text x="205" y="140.5" text-anchor="middle" style="fill:{t["on"]};font-size:14.5px">Difference 0.00</text></g>'
    return b, css


def piece(x, y, s, e):
    """Jigsaw outline. e = (top, right, bottom, left): 1 tab out, -1 socket, 0 flat."""
    def side(ux, uy, nx, ny, k):
        if not k:
            return f"l{ux * s} {uy * s}"
        p = lambda a, b: f"{(ux * a + nx * b * k) * s:.1f} {(uy * a + ny * b * k) * s:.1f}"
        return f"l{p(.38, 0)}c{p(.06, .05)} {p(-.08, .1)} {p(-.06, .17)}c{p(.02, .1)} {p(.34, .1)} {p(.36, 0)}c{p(.02, -.07)} {p(-.12, -.12)} {p(-.06, -.17)}l{p(.38, 0)}"
    return f"M{x} {y}" + side(1, 0, 0, -1, e[0]) + side(0, 1, 1, 0, e[1]) + side(-1, 0, 0, 1, e[2]) + side(0, -1, -1, 0, e[3]) + "Z"


def m_jigsaw(t):
    css = """.p{animation:p 8s cubic-bezier(.3,.8,.3,1) infinite}@keyframes p{0%,12%{transform:translate(82px,6px) rotate(14deg)}38%{transform:translate(8px,-4px) rotate(2deg)}42%,100%{transform:none}}
.q{animation:q 8s cubic-bezier(.3,.8,.3,1) infinite}@keyframes q{0%,44%{transform:translate(-78px,-18px) rotate(-12deg)}70%{transform:translate(-8px,3px) rotate(-2deg)}74%,100%{transform:none}}.p,.q{transform-box:fill-box;transform-origin:center}"""
    s, X, Y = 60, 115, 22
    v = [[1, -1], [-1, 1]]
    h = [1, -1, 1]
    cols = [["blue", "pale", "blue"], ["pale", "blue", "pale"]]
    still = moving = ""
    for r in range(2):
        for c in range(3):
            e = (0 if r == 0 else -h[c], v[r][c] if c < 2 else 0, h[c] if r == 0 else 0, -v[r][c - 1] if c else 0)
            p = f'<path d="{piece(X + c * s, Y + r * s, s, e)}" fill="{t[cols[r][c]]}" stroke="{t["panel"]}" stroke-width="2"'
            if (r, c) == (0, 2):
                moving += f'<g class="p">{p}/></g>'
            elif (r, c) == (1, 0):
                moving += f'<g class="q">{p}/></g>'
            else:
                still += p + "/>"
    return still + moving, css


MOTIF = {"tsunagu": m_tsunagu, "code-snippet": m_code, "ledgerly": m_ledger, "jigjam": m_jigsaw}


def project(key, t):
    name, lines, tech = PROJECTS[key]
    b, css = MOTIF[key](t)
    H = 290
    body = (frame(H, t) + b + f'<path d="M0 160H{CW}" stroke="{t["line"]}" stroke-width="1.5"/>'
            + text(24, 193, name, "b", 22) + "".join(text(24, 218 + i * 21, l, size=15.5) for i, l in enumerate(lines))
            + text(24, 270, tech, "s", 14.5))
    return svg(CW, H, body, t, css, f"{name}. {' '.join(lines)} {tech}.")


def main():
    store = HERE / "data.json"
    if "--fetch" in sys.argv:
        store.write_text(json.dumps(fetch()))
    data = json.loads(store.read_text())
    OUT.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        pics = {"hero": hero(data, t), "months": rhythm(data, t), "languages": languages(data, t)}
        pics |= {k: stack(k, t) for k in STACK} | {k: project(k, t) for k in PROJECTS}
        for k, s in pics.items():
            (OUT / f"{k}-{mode}.svg").write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main()
