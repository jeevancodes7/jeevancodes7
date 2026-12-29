"""Draw the profile panels as SVG. Standard library only.

python tools/build.py                 every panel
python tools/build.py live            only the heatmap and stats (run daily by GitHub Actions)

Both need GITHUB_TOKEN and GITHUB_REPOSITORY_OWNER.
"""
import base64
import datetime
import json
import os
import pathlib
import sys
import textwrap
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
GLYPHS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
ICONS = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))

# Colours taken from assets/about.gif
INK, MUTE, BG, EDGE, CHIP = "#F4F0FF", "#A99FD0", "#0B0722", "#33206E", "#150D38"
PINK, CYAN = "#FF5FC4", "#62E8FE"
HEAT = ["#3B1C86", "#6E2FD0", "#BF45E6", PINK]
EMPTY = "#181038"
CSS = ("@keyframes in{from{opacity:.4;transform:translateY(-6px)}}@keyframes glow{50%{opacity:.55}}@keyframes blink{50%{opacity:0}}"
       ".i{animation:in .5s both}.g{animation:glow 3.2s infinite}.b{animation:blink 1.2s steps(1) infinite}"
       "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")

ABOUT = ["I build AI agents that use real tools, follow clear limits, and know when to ask a person.",
         "Full stack too: from the API and database to the interface."]
NOW = [("agentic-ai", "a model that acts, not just answers"),
       ("tool-calling", "the model picks the tool, code checks the move"),
       ("human-in-the-loop", "knowing when an agent should stop and ask"),
       ("multilingual-ai", "people mix languages mid-sentence, agents must keep up"),
       ("real-time-chat", "one thought, five messages, one clear reply"),
       ("llm-evals", "proving it works, not hoping it does"),
       ("rag", "answers that can show their source")]
STACK = [("languages", ["Python", "TypeScript", "JavaScript", "SQL"]),
         ("frameworks", ["FastAPI", "React", "Next.js", "Node.js", "Pydantic", "SQLAlchemy", "Vite", "Leaflet"]),
         ("agents", ["LangGraph", "LangChain", "MCP"]),
         ("models", ["Mistral AI", "gpt-oss", "Groq", "vLLM", "LiteLLM", "Hugging Face"]),
         ("databases", ["PostgreSQL", "Qdrant"]),
         ("infra", ["Docker", "AWS", "GitHub Actions"])]
BUTTONS = ["GitHub", "LinkedIn", "Email"]


def text(s, x, y, size=15, fill=INK, bold=False, anchor="start"):
    adv, k = size * .6, size / 1000
    if anchor != "start":
        x -= len(s) * adv / (2 if anchor == "middle" else 1)
    font = GLYPHS["700" if bold else "400"]
    glyphs = "".join(f'<path transform="translate({i * 600})" d="{font[c]}"/>' for i, c in enumerate(s) if c != " ")
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.4f})">{glyphs}</g>'


def square(x, y, s, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{s * .16:.1f}" fill="{fill}"{extra}/>'


def panel(name, w, h, title, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t"><title id="t">{title}</title>'
           f'<style>{CSS}</style><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{EDGE}"/>{body}</svg>\n')
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def label(title, note, pad):
    return square(pad, 25, 11, PINK, ' class="g"') + text(title, pad + 21, 36, 16, bold=True) + text(note, pad + 21 + (len(title) + 2) * 9.6, 36, 14, MUTE)


def hero(sm):
    w, h, pad, fs = (420, 214, 26, 15.5) if sm else (840, 200, 40, 16.5)
    user, rest, line = "jeevancodes7@github", " ~ $ whoami", "I build agents that finish the job."
    tools = "LangGraph / MCP / FastAPI"
    body = text(user, pad, 54, fs, CYAN) + text(rest, pad + len(user) * fs * .6, 54, fs, MUTE)
    if sm:
        body += text("I build agents", pad, 98, 24) + text("that finish the job.", pad, 130, 24)
        y = 174
    else:
        body += text(line, pad, 108, 27)
        y = 155
    body += text(tools, pad, y, fs, MUTE)
    body += f'<rect class="b" x="{pad + (len(tools) + (1 if sm else 4)) * fs * .6:.1f}" y="{y - fs * .92:.1f}" width="{fs * .6:.1f}" height="{fs * 1.2:.1f}" fill="{PINK}"/>'
    panel("hero" + sm, w, h, "Jeevan Shetty D. " + line + " " + tools.replace(" /", ",") + ".", body)


def about(sm):
    gif = base64.b64encode((OUT / "about.gif").read_bytes()).decode()
    pad, fs, lh = (24, 16, 25) if sm else (28, 16, 26)
    parts = [textwrap.wrap(part, 38) for part in ABOUT]
    body, y = label("about", "cat about.md", pad), 76
    for part in parts:
        for line in part:
            body += text(line, pad, y, fs)
            y += lh
        y += 10
    w, h, box = (420, y + 226, (0, y - 10, 420, 236)) if sm else (840, 236, (420, 0, 420, 236))
    x0, y0, bw, bh = box
    clip = f'<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9.5"/></clipPath>'
    body += f'{clip}<g clip-path="url(#c)"><image x="{x0}" y="{y0}" width="{bw}" height="{bh}" preserveAspectRatio="xMidYMid slice" href="data:image/gif;base64,{gif}"/></g>'
    body += f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{EDGE}"/>'
    panel("about" + sm, w, h, "About. " + " ".join(ABOUT), body)


def now(sm):
    w, pad = (420, 24) if sm else (840, 28)
    y, body, marks = 74, "", []
    for i, (name, desc) in enumerate(NOW):
        marks.append(y)
        body += text(name, pad + 27, y, 16, PINK if i == 0 else INK, bold=True)
        if sm:
            for line in textwrap.wrap(desc, 36):
                y += 23
                body += text(line, pad + 27, y, 15.5, MUTE)
            y += 34
        else:
            body += text(desc, pad + 216, y, 15, MUTE)
            y += 34
    rail = f'<path d="M{pad + 5.5} {marks[0] - 5}V{marks[-1] - 5}" stroke="{HEAT[1]}" stroke-width="2"/>'
    rail += "".join(square(pad, m - 11, 11, PINK if i == 0 else HEAT[2], f' class="g" style="animation-delay:{i * .4}s"') for i, m in enumerate(marks))
    panel("now" + sm, w, y - 6, "Working on. " + ". ".join(f"{n}: {d}" for n, d in NOW) + ".", label("working on", "git branch", pad) + rail + body)


def stack(sm):
    w, pad, fs, ch, ic, gap = (420, 24, 14, 38, 18, 6) if sm else (840, 28, 15, 40, 18, 6)
    y, body, k = 62, label("Tech Stack", "ls tech-stack/", pad), 0
    for name, items in STACK:
        if sm:
            body += text(name, pad, y + 13, 14.5, MUTE)
            y += 24
        else:
            body += text(name, pad, y + ch / 2 + 5, 15, MUTE)
        x0 = x = pad if sm else 131
        for item in items:
            cw = len(item) * fs * .6 + ic + (26 if sm else 24)
            if x + cw > w - pad + 4:
                x, y = x0, y + ch + gap
            icon = ICONS[item]
            paint = f'fill="none" stroke="{icon["fill"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"' if icon.get("line") else f'fill="{icon["fill"] or INK}" fill-rule="evenodd"'
            paths = "".join(f'<path d="{d}"/>' for d in icon["d"])
            body += (f'<g class="i" style="animation-delay:{k * .05:.2f}s"><rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="6" fill="{CHIP}" stroke="{EDGE}"/>'
                     f'<g transform="translate({x + (9 if sm else 8):.1f} {y + (ch - ic) / 2}) scale({ic / 24:.4f})" {paint}>{paths}</g>{text(item, x + ic + (17 if sm else 16), y + ch / 2 + 5, fs)}</g>')
            x += cw + gap
            k += 1
        y += ch + (16 if sm else 12)
    panel("stack" + sm, w, y + 10, "Tech stack. " + " ".join(f"{n}: {', '.join(i)}." for n, i in STACK), body)


def fetch():
    login = os.environ["GITHUB_REPOSITORY_OWNER"]
    query = """query($login: String!) { user(login: $login) {
      createdAt
      merged: pullRequests(states: MERGED) { totalCount }
      repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
        nodes { name isEmpty languages(first: 30) { edges { node { name } } } } }
      contributionsCollection { totalCommitContributions
        contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": query, "variables": {"login": login}}).encode(),
                                 headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")
    user = data["data"]["user"]
    repos = [n for n in user["repositories"]["nodes"] if not n["isEmpty"] and n["name"].lower() != login.lower()]
    languages = {edge["node"]["name"] for repo in repos for edge in repo["languages"]["edges"]}
    joined = datetime.date.fromisoformat(user["createdAt"][:10])
    facts = [(user["merged"]["totalCount"], "merged PRs", "all time"), (user["contributionsCollection"]["totalCommitContributions"], "commits", "past year"),
             (len(repos), "repositories", "public"), (len(languages), "languages", "in my repos"), (joined.year, "joined GitHub", f"in {joined:%B}")]
    days = [(datetime.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in user["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return days, [f for f in facts if f[0]][:4]


def stats(sm, facts):
    w, h, pad = (420, 272, 24) if sm else (840, 190, 28)
    body = label("stats", "public GitHub data", pad)
    for i, (num, what, when) in enumerate(facts):
        x, y = (pad + i % 2 * 196, 96 + i // 2 * 92) if sm else (pad + i * 204, 102)
        if i and not sm:
            body += f'<path d="M{x - 24} 68V160" stroke="{EDGE}" stroke-width="1.5"/>'
        value = str(num) if what == "joined GitHub" else f"{num:,}"
        body += text(value, x, y, 32 if sm else 36, INK, bold=True) + text(what, x, y + 27, 14 if sm else 15, CYAN) + text(when, x, y + 48, 13, MUTE)
    panel("stats" + sm, w, h, "GitHub stats. " + ". ".join(f"{a} {b}, {c}" for a, b, c in facts) + ".", body)


def contact(sm):
    w, h, lines = (420, 132, ["Into agents that do real work?", "Let's talk."]) if sm else (840, 122, ["Into agents that do real work? Let's talk."])
    body = label("contact", "say hello", 24 if sm else 28)
    body += "".join(text(s, 24 if sm else 28, 80 + i * 27, 18 if sm else 21, INK if i == 0 else MUTE, bold=i == 0) for i, s in enumerate(lines))
    panel("contact" + sm, w, h, "Contact. " + " ".join(lines), body)


def button(name):
    w, h, icon = round(len(name) * 9.6 + 62), 46, ICONS[name]
    paths = "".join(f'<path d="{d}"/>' for d in icon["d"])
    panel("button-" + name.lower(), w, h, name, f'<g transform="translate(17 13.5) scale(.79)" fill="{icon["fill"] or INK}">{paths}</g>' + text(name, 45, 28.5, 16, bold=True))


def contributions(sm, days):
    active = sorted(n for _, n in days if n)
    cuts = [active[min(len(active) - 1, int(len(active) * q))] for q in (.25, .5, .75)] if active else [0, 0, 0]
    start = days[0][0] - datetime.timedelta(days=(days[0][0].weekday() + 1) % 7)
    weeks = {}
    for d, n in days:
        weeks.setdefault((d - start).days // 7, []).append((d, n))
    keep = sorted(weeks)[-26 if sm else -53:]
    w, pad, pitch = (420, 24, 14.4) if sm else (840, 28, 14.8)
    body, last, last_x = label("contributions", "last 6 months" if sm else "last 12 months", pad), None, -99
    for i, wk in enumerate(keep):
        x, first = pad + i * pitch, weeks[wk][0][0]
        if first.month != last:
            if x - last_x > 40 and x < w - pad - 24:
                body += text(f"{first:%b}", x, 71, 13, MUTE)
                last_x = x
            last = first.month
        cells = "".join(square(x, 82 + (d.weekday() + 1) % 7 * pitch, pitch * .82, HEAT[sum(n > c for c in cuts)] if n else EMPTY) for d, n in weeks[wk])
        body += f'<g class="i" style="animation-delay:{i * (.04 if sm else .02):.2f}s">{cells}</g>'
    y, busy = 82 + 7 * pitch + 32, max(days, key=lambda t: t[1])
    facts = [(f"{sum(active):,}", "in the last year"), (f"{len(active)}", "active day" + "s" * (len(active) != 1))]
    if active:
        facts.append((f"{busy[1]}", f"on the busiest day, {busy[0]:%b} {busy[0].day}"))
    x = pad
    for i, (num, what) in enumerate(facts):
        body += text(num, x, y, 17, PINK, bold=True) + text(what, x + len(num) * 10.2 + 9, y, 15, MUTE)
        if sm:
            y += 26
        else:
            x += len(num) * 10.2 + 9 + len(what) * 9 + 34
    panel("contributions" + sm, w, round(y - 4 if sm else y + 24), "GitHub contributions. " + ". ".join(f"{a} {b}" for a, b in facts) + ".", body)


if __name__ == "__main__":
    calendar, numbers = fetch()
    live = "live" in sys.argv[1:]
    for size in ("", "-sm"):
        contributions(size, calendar)
        stats(size, numbers)
        if not live:
            for draw in (hero, about, now, stack, contact):
                draw(size)
    if not live:
        for item in BUTTONS:
            button(item)
