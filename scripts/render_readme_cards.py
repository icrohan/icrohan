"""Render the README cards from data/github.json into cards/dark/*.svg and cards/light/*.svg.

The cards are shown through <img>, so each SVG carries everything it needs: an inline <style> with CSS keyframes and fonts embedded as
base64 WOFF2 data URIs (subset to ASCII plus a few symbols, see fonts/). Every animation is CSS, so prefers-reduced-motion switches all of
it off and each card falls back to its final frame. STATIC=1 renders that final frame for screenshots.

    python scripts/render_readme_cards.py          # animated
    STATIC=1 python scripts/render_readme_cards.py  # final frame only

Standard library only.
"""
from __future__ import annotations

import base64
import datetime as dt
import html
import json
import os
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "github.json").read_text(encoding="utf-8"))
STATIC = os.environ.get("STATIC") == "1"
W = 840

# ---------------------------------------------------------------- content (edit here)

SITE = "https://icrohan.github.io"
ROLE = "Forward Deployed AI Engineer · PerceptOV Labs"
TAGLINE = ["Generative AI engineer and full-stack developer working across",
           "LLM applications, computer vision, IoT and robotics."]
META = "Bangalore, IN  ·  GenAI  ·  Vision  ·  Robotics  ·  IoT"

# The four worlds match the four modes of icrohan.github.io. Each counts the public repos listed for it (only repos that exist are counted).
WORLDS = [
    {"key": "vision", "label": "Vision", "noun": "vision repos", "flagship": "People counting, live",
     "sub": "OpenCV · directional tracking",
     "repos": ["Computer-vision", "Real-Time-Face-Position-Tracking",
               "Real-Time-People-Counting-System-Using-OpenCV-and-Directional-Tracking", "Body-Posture", "Face-Detection",
               "Hand-Detection", "Volume-Control", "OpenCV", "Image-Video-Processing", "AirBrush-AI", "Plant-disease-Detection",
               "Freshness-of-Produce"]},
    {"key": "neural", "label": "Neural", "noun": "GenAI / ML repos", "flagship": "RAG conversational agent",
     "sub": "retrieval · LLM · agents",
     "repos": ["Intelligent-RAG-Based-Conversational-Agent", "Smart-Chat-Bot", "Reflex-agent", "Deep-Learning", "Text-to-Speech"]},
    {"key": "robot", "label": "Robot", "noun": "robotics repos", "flagship": "Human-following robot",
     "sub": "OpenCV · ESP32 · motors",
     "repos": ["AI-Companion-Robot", "AI-Voice-Controlled-Robotic-Assistant", "Human-Following-Robot", "Ball-Following-Robot",
               "Face-Tracking-Device"]},
    {"key": "iot", "label": "IoT", "noun": "IoT repos", "flagship": "Smart greenhouse",
     "sub": "ESP32 · ESP-NOW · LoRa · MQTT",
     "repos": ["Smart-Greenhouse-IoT-Monitoring-System", "smart-healthcare-IoT", "Smart-Home-Automation",
               "Solar-Powered-Real-Time-Outdoor-Air-Quality-Monitoring-System", "IoT-Based-RFID-Student-Identification-System",
               "IoT--Ethereum-Private-Network-chain", "Touch-Controlled-LED-Blink-with-OpenCV-ESP32", "opencv---Led"]},
]

PROJECTS = [
    {"slug": "egocentric-video-qc-platform", "world": "vision", "title": "Egocentric Video QC",
     "blurb": "Separating useful work footage from noise in hours-long first-person video, with pose-level QC.",
     "stack": ["Python", "OpenCV", "FFmpeg", "YOLO Pose", "MediaPipe"]},
    {"slug": "video-intelligence-campus-safety", "world": "vision", "title": "Campus Safety Video AI",
     "blurb": "Turning raw CCTV footage into structured, reviewable vehicle events.",
     "stack": ["Python", "OpenCV", "YOLO", "Tracking", "OCR"]},
    {"slug": "luna-humanoid-robot", "world": "robot", "title": "Luna, a Humanoid Robot",
     "blurb": "A 3D-printed humanoid that sees, talks and shakes hands.",
     "stack": ["Python", "OpenCV", "LLM APIs", "pyttsx3", "Servos"]},
    {"slug": "releasepilot", "world": "full-stack", "title": "ReleasePilot",
     "blurb": "A Jira-inspired product lifecycle platform on Spring Cloud microservices.",
     "stack": ["React", "Vite", "Java", "Spring Boot", "Spring Cloud"]},
]

RECOGNITION = [
    {"n": 4, "suffix": "×", "label": "hackathon wins"},
    {"n": 44, "suffix": "", "label": "newspaper & TV features"},
    {"n": 2, "suffix": "", "label": "certifications", "note": "OCI · Claude Architect"},
    {"n": None, "text": "B.Tech", "label": "Internet of Things", "note": "KL University"},
]

STACK = OrderedDict([
    ("Languages", ["Python", "C++", "Java", "JavaScript", "TypeScript", "Dart", "SQL"]),
    ("AI / ML", ["PyTorch", "TensorFlow", "OpenCV", "YOLO", "MediaPipe", "LLMs", "RAG"]),
    ("Web", ["React", "Next.js", "Node.js", "Express", "FastAPI", "Spring Boot"]),
    ("Cloud", ["AWS", "Docker", "Git", "PostgreSQL", "MySQL"]),
    ("Hardware", ["ESP32", "Arduino", "Raspberry Pi", "MQTT", "LoRa"]),
])

EXPERIENCE = [
    {"org": "PerceptOV Labs", "role": "Forward Deployed AI Engineer", "when": "now",
     "what": "AI video processing, annotation and QC pipelines"},
    {"org": "Cognizant", "role": "Full Stack Engineer Intern", "when": "Apr – Aug 2026",
     "what": "React · Spring Cloud microservices · JWT/RBAC · Resilience4j"},
    {"org": "Outlier AI", "role": "LLM Evaluation & Prompt Engineer", "when": "",
     "what": "Evaluating model responses, prompt quality and behaviour"},
]

# ---------------------------------------------------------------- palette (from icrohan.github.io)

THEMES = {
    "dark": {"bg": "#0f0f12", "bg2": "#16161a", "fg": "#ececee", "soft": "#b4b4bc", "muted": "#7d7d88", "line": "#ffffff12",
             "line2": "#ffffff24", "accent": "#f2a65a",
             "vision": "#5fd39a", "neural": "#a48bff", "robot": "#f2a65a", "iot": "#4cc2ff"},
    "light": {"bg": "#ffffff", "bg2": "#f0eee9", "fg": "#111113", "soft": "#3b3b42", "muted": "#6b6b75", "line": "#11111314",
              "line2": "#11111329", "accent": "#b85c12",
              "vision": "#0d7f52", "neural": "#6342d6", "robot": "#b85c12", "iot": "#0a74ad"},
}

# The page plays top to bottom: each card starts a little after the one above.
START = {"hero": 0.0, "graph": 0.8, "activity": 1.4, "tiles": 2.0, "projects": 2.6, "recognition": 3.0, "stack": 3.3,
         "experience": 3.5}

FONTS = {"serif": ("IS", "serif.woff2", "normal", 400), "serif-i": ("IS", "serif-italic.woff2", "italic", 400),
         "sans": ("Geist", "geist-400.woff2", "normal", 400), "sans-b": ("Geist", "geist-600.woff2", "normal", 600),
         "mono": ("GM", "mono-400.woff2", "normal", 400), "mono-b": ("GM", "mono-500.woff2", "normal", 500)}

e = lambda s: html.escape(str(s), quote=True)


def font_css(names) -> str:
    out = []
    for n in names:
        fam, file, style, weight = FONTS[n]
        b64 = base64.b64encode((ROOT / "fonts" / file).read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
                   f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return "".join(out)


BASE_CSS = """
.serif{font-family:'IS',Georgia,serif}.it{font-style:italic}.sans{font-family:'Geist',system-ui,sans-serif}
.mono{font-family:'GM',ui-monospace,monospace}.b{font-weight:600}.mb{font-weight:500}.up{text-transform:uppercase;letter-spacing:.08em}
.fb{transform-box:fill-box;transform-origin:center}.bot{transform-box:fill-box;transform-origin:50% 100%}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{0%{opacity:0;transform:scale(.2)}70%{opacity:1;transform:scale(1.18)}100%{opacity:1;transform:scale(1)}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes ring{0%{opacity:.55;transform:scale(1)}100%{opacity:0;transform:scale(4.5)}}
@keyframes beat{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes nudge{0%,100%{transform:none}50%{transform:translate(3px,-3px)}}
@keyframes swing{0%{opacity:0;transform:translateY(70px) rotate(-7deg)}60%{opacity:1;transform:translateY(-7px) rotate(1.5deg)}
80%{transform:translateY(2px) rotate(-.4deg)}100%{opacity:1;transform:none}}
@keyframes flash{0%,100%{opacity:1}}
@keyframes sweep{0%{transform:translateX(0)}22%,100%{transform:translateX(var(--d))}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def anim(name, dur, delay, ease="cubic-bezier(.2,.8,.2,1)", extra="both") -> str:
    return f'style="animation:{name} {dur}s {ease} {delay:.2f}s {extra}"'


def svg(w, h, t, fonts, body, title, extra_css="", frame=True) -> str:
    css = font_css(fonts) + BASE_CSS + extra_css
    if STATIC:
        css += "*{animation:none!important}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{e(title)}"><title>{e(title)}</title><style>{css}</style>'
            + (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{t["bg"]}" stroke="{t["line2"]}"/>' if frame else "") + body + "</svg>")


def countup(x, y, n, start, attrs, suffix="", frames=18, dur=0.9) -> str:
    """Count from 0 to n: one text element per value, each shown for a moment. CSS only (no SMIL), so reduced motion shows n at once."""
    vals, seen = [], set()
    for i in range(1, frames):
        p = i / frames
        v = round(n * (1 - (1 - p) ** 3))
        if v not in seen and v != n:
            seen.add(v)
            vals.append((i, v))
    step = dur / frames
    out = [f'<text x="{x}" y="{y}" {attrs} opacity="0" style="animation:flash {step:.3f}s linear {start + i*step:.3f}s 1">{v}{e(suffix)}</text>'
           for i, v in vals]
    out.append(f'<text x="{x}" y="{y}" {attrs} {anim("fade", .15, start + dur, "linear")}>{n}{e(suffix)}</text>')
    return "".join(out)


def wrap(text, width) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return lines + [cur] if cur else lines


def shine(id_, color, w, h, delay, period=6.0, angle=20) -> tuple[str, str]:
    """A soft band that sweeps across a clipped area every few seconds. Returns (defs, element)."""
    defs = (f'<linearGradient id="{id_}g" x1="0" x2="1" y1="0" y2="0" gradientTransform="rotate({angle})">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset=".5" stop-color="{color}" stop-opacity=".85"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>')
    el = (f'<rect x="-160" y="-20" width="140" height="{h+40}" fill="url(#{id_}g)" '
          f'style="--d:{w+200}px;animation:sweep {period}s ease-in-out {delay:.2f}s infinite"/>')
    return defs, el


# ---------------------------------------------------------------- stats

days = [(dt.date.fromisoformat(d["date"]), d["count"]) for d in DATA["contributions"]]
counts = dict(days)
TOTAL = sum(c for _, c in days)
ACTIVE = sum(1 for _, c in days if c)
busiest_day, busiest = max(days, key=lambda dc: (dc[1], dc[0]))


def streaks():
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur, i = 0, len(days) - 1
    if days[i][1] == 0:  # today may not have started yet
        i -= 1
    while i >= 0 and days[i][1]:
        cur, i = cur + 1, i - 1
    return cur, longest


CUR_STREAK, LONG_STREAK = streaks()
last = days[-1][0]
MONTHS = []
y, m = last.year, last.month
for _ in range(12):
    MONTHS.append((y, m, sum(c for d, c in days if d.year == y and d.month == m)))
    y, m = (y, m - 1) if m > 1 else (y - 1, 12)
MONTHS.reverse()
REPOS = {r["name"]: r for r in DATA["repos"] if not r["fork"]}
fmt_day = lambda d: d.strftime("%b ") + str(d.day) + d.strftime(", %Y")


# ---------------------------------------------------------------- cards

def hero(t) -> str:
    s = START["hero"]
    body = []
    body.append(f'<g {anim("fade", .6, s)}><circle cx="44" cy="46" r="4" fill="{t["accent"]}" style="animation:beat 2.4s ease-in-out infinite"/>'
                f'<circle class="fb" cx="44" cy="46" r="4" fill="none" stroke="{t["accent"]}" opacity="0" '
                f'style="animation:ring 2.4s ease-out {s+.6:.2f}s infinite"/>'
                f'<text x="58" y="50" class="mono mb up" font-size="11.5" fill="{t["muted"]}">{e(ROLE)}</text></g>')
    defs, sh = shine("nm", t["accent"], 470, 80, s + 1.6, 6.5)
    body.append(f'<defs>{defs}<clipPath id="nmc"><text x="36" y="206" class="serif it" font-size="78">Immidichetty.</text></clipPath></defs>')
    body.append(f'<text x="36" y="132" class="serif" font-size="78" fill="{t["fg"]}" {anim("rise", .8, s+.15)}>Rohan</text>')
    body.append(f'<g {anim("rise", .8, s+.35)}><text x="36" y="206" class="serif it" font-size="78" fill="{t["fg"]}">Immidichetty'
                f'<tspan fill="{t["accent"]}">.</tspan></text><g clip-path="url(#nmc)">{sh}</g></g>')
    for i, line in enumerate(TAGLINE):
        body.append(f'<text x="38" y="{248 + i*22}" class="sans" font-size="15.5" fill="{t["soft"]}" {anim("rise", .7, s+.6+i*.08)}>{e(line)}</text>')
    body.append(f'<text x="38" y="312" class="mono up" font-size="10.5" fill="{t["muted"]}" {anim("fade", .6, s+.9)}>{e(META)}</text>')

    # terminal panel, printing in line by line
    px, py, pw, ph = 528, 34, 280, 288
    body.append(f'<g {anim("fade", .5, s+.3)}><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
                f'<text x="{px+16}" y="{py+24}" class="mono" font-size="11" fill="{t["muted"]}">~/rohan</text>'
                f'<line x1="{px}" y1="{py+38}" x2="{px+pw}" y2="{py+38}" stroke="{t["line"]}"/></g>')
    lines = [("$", "whoami"), ("", "rohan immidichetty"), ("$", "cat now.txt"), ("", "egocentric video QC"),
             ("", "@ perceptov labs"), ("$", "ls ./worlds"), ("w", ""), ("$", "cat focus.txt"), ("", "agents · CV pipelines"),
             ("", "robots that leave the demo")]
    yy = py + 64
    for i, (k, txt) in enumerate(lines):
        d = s + .7 + i * .16
        if k == "$":
            el = (f'<text x="{px+16}" y="{yy}" class="mono" font-size="12.5"><tspan fill="{t["accent"]}">$ </tspan>'
                  f'<tspan fill="{t["fg"]}">{e(txt)}</tspan></text>')
        elif k == "w":
            parts, xx = [], px + 16
            for w_ in WORLDS:
                parts.append(f'<tspan x="{xx}" fill="{t[w_["key"]]}">{w_["key"]}</tspan>')
                xx += 7.6 * len(w_["key"]) + 14
            el = f'<text y="{yy}" class="mono" font-size="12.5">{"".join(parts)}</text>'
        else:
            el = f'<text x="{px+16}" y="{yy}" class="mono" font-size="12.5" fill="{t["soft"]}">{e(txt)}</text>'
        body.append(f'<g {anim("fade", .05, d, "linear")}>{el}</g>')
        yy += 21
    body.append(f'<g {anim("fade", .05, s + .7 + len(lines)*.16, "linear")}><text x="{px+16}" y="{yy+2}" class="mono" font-size="12.5" '
                f'fill="{t["accent"]}">$ <tspan style="animation:blink 1.1s steps(1) infinite">█</tspan></text></g>')
    return svg(W, 350, t, ["serif", "serif-i", "sans", "mono", "mono-b"], "".join(body),
               "Rohan Immidichetty, " + ROLE + ". " + " ".join(TAGLINE))


def graph(t) -> str:
    s = START["graph"]
    first = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)  # the Sunday that starts the first column
    nz = sorted(c for _, c in days if c)
    q = [nz[int(len(nz) * f)] if nz else 1 for f in (.25, .5, .75)]
    level = lambda c: 0 if c == 0 else 1 + sum(c > x for x in q)
    op = {1: .32, 2: .55, 3: .78, 4: 1}
    x0, y0, cell, gap = 70, 74, 11, 3
    css = "".join(f".k{i}{{animation-delay:{s + .25 + i*.022:.3f}s}}" for i in range(54))
    css += ".c{animation:pop .4s cubic-bezier(.2,.8,.2,1) both}"
    body = [f'<g {anim("rise", .7, s)}><text x="36" y="48" class="serif" font-size="30" fill="{t["fg"]}">{TOTAL} '
            f'<tspan class="it" fill="{t["accent"]}">contributions</tspan></text></g>',
            f'<text x="{W-36}" y="46" text-anchor="end" class="mono up" font-size="10.5" fill="{t["muted"]}" {anim("fade", .6, s+.2)}>'
            f'last 12 months · updated {e(DATA["fetched_at"])}</text>']
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body.append(f'<text x="36" y="{y0 + r*(cell+gap) + 9}" class="mono" font-size="9.5" fill="{t["muted"]}">{lab}</text>')
    seen, last_col = set(), -9
    for d, c in days:
        col = (d - first).days // 7
        row = (d.weekday() + 1) % 7
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        if row == 0 and (d.year, d.month) not in seen and col < 51:
            seen.add((d.year, d.month))
            if col - last_col >= 3:  # skip a label that would collide with the one before it
                last_col = col
                body.append(f'<text x="{x}" y="{y0 - 10}" class="mono" font-size="9.5" fill="{t["muted"]}">{d.strftime("%b")}</text>')
        lv = level(c)
        fill = t["line2"] if lv == 0 else t["accent"]
        opa = "" if lv == 0 else f' fill-opacity="{op[lv]}"'
        tip = f"{c} contribution{'s' if c != 1 else ''} on {fmt_day(d)}"
        body.append(f'<rect class="c fb k{col}" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"{opa}><title>{tip}</title></rect>')
    # legend
    lx = W - 36 - 5 * (cell + gap) - 70
    body.append(f'<text x="{lx}" y="{y0 + 7*(cell+gap) + 22}" class="mono" font-size="9.5" fill="{t["muted"]}">less</text>')
    for i in range(5):
        fill, opa = (t["line2"], 1) if i == 0 else (t["accent"], op[i])
        body.append(f'<rect x="{lx + 30 + i*(cell+gap)}" y="{y0 + 7*(cell+gap) + 13}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}" fill-opacity="{opa}"/>')
    body.append(f'<text x="{lx + 30 + 5*(cell+gap) + 4}" y="{y0 + 7*(cell+gap) + 22}" class="mono" font-size="9.5" fill="{t["muted"]}">more</text>')
    return svg(W, 210, t, ["serif", "serif-i", "mono"], "".join(body),
               f"Contribution graph: {TOTAL} contributions in the last 12 months", css)


def activity(t) -> str:
    s = START["activity"]
    best = max(range(12), key=lambda i: (MONTHS[i][2], i))
    top = max(1, MONTHS[best][2])
    bx, by, bw, gap, hmax = 40, 196, 26, 13, 120
    body = [f'<text x="36" y="46" class="mono up" font-size="10.5" fill="{t["muted"]}" {anim("fade", .5, s)}>contributions per month</text>']
    for i, (y, m, c) in enumerate(MONTHS):
        x = bx + i * (bw + gap)
        h = max(3, round(hmax * c / top)) if c else 3
        fill = t["accent"] if i == best else t["line2"]
        d = s + .2 + i * .06
        body.append(f'<rect x="{x}" y="{by - hmax}" width="{bw}" height="{hmax}" rx="5" fill="{t["line"]}"/>')
        body.append(f'<rect class="bot" x="{x}" y="{by - h}" width="{bw}" height="{h}" rx="5" fill="{fill}" '
                    f'style="animation:grow .7s cubic-bezier(.2,.8,.2,1) {d:.2f}s both"><title>{c} in {dt.date(y, m, 1).strftime("%B %Y")}</title></rect>')
        body.append(f'<text x="{x + bw/2}" y="{by + 18}" text-anchor="middle" class="mono" font-size="9.5" '
                    f'fill="{t["fg"] if i == best else t["muted"]}">{dt.date(y, m, 1).strftime("%b")}</text>')
        if i == best:
            body.append(f'<g class="fb" style="animation:pop .5s cubic-bezier(.2,.8,.2,1) {s + 1.1:.2f}s both">'
                        f'<text x="{x + bw/2}" y="{by - h - 9}" text-anchor="middle" class="serif" font-size="22" fill="{t["accent"]}">{c}</text></g>')
    langs = {}
    for r in REPOS.values():
        if r["language"]:
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    top_lang, top_n = max(langs.items(), key=lambda kv: kv[1]) if langs else ("-", 0)
    # A streak is shown only when it says something; otherwise breadth (repos, top language) says more.
    first_stats = [(CUR_STREAK, "current streak", "days")] if CUR_STREAK >= 7 else [(len(REPOS), "public repos", f"{len(langs)} languages")]
    stats = first_stats + [(ACTIVE, "active days", "last 12 months"), (busiest, "busiest day", fmt_day(busiest_day)),
                           (top_lang, "top language", f"{top_n} repos")]
    sx0 = 540
    body.append(f'<line x1="{sx0 - 24}" y1="40" x2="{sx0 - 24}" y2="214" stroke="{t["line"]}"/>')
    for i, (v, lab, unit) in enumerate(stats):
        x, y = sx0 + (i % 2) * 140, 92 + (i // 2) * 92
        d = s + .5 + i * .12
        body.append(f'<g {anim("rise", .6, d)}><text x="{x}" y="{y - 40}" class="mono up" font-size="9.5" fill="{t["muted"]}">{e(lab)}</text>'
                    f'<text x="{x}" y="{y + 18}" class="mono" font-size="10" fill="{t["muted"]}">{e(unit)}</text></g>')
        if isinstance(v, int):
            body.append(countup(x, y, v, d + .1, f'class="serif" font-size="40" fill="{t["fg"]}"'))
        else:
            body.append(f'<text x="{x}" y="{y}" class="serif" font-size="40" fill="{t["fg"]}" {anim("rise", .6, d + .1)}>{e(v)}</text>')
    return svg(W, 236, t, ["serif", "mono"], "".join(body),
               f"Monthly contributions. {len(REPOS)} public repos, {ACTIVE} active days, "
               f"busiest day {fmt_day(busiest_day)} with {busiest}.")


def tile(t, i, w_) -> str:
    s = START["tiles"] + i * .16
    c = t[w_["key"]]
    n = sum(1 for r in w_["repos"] if r in REPOS)
    tw, th = 200, 236
    defs, sh = shine(f"t{i}", c, tw, th, s + 2.2 + i * .5, 7.0, 25)
    body = [f'<defs>{defs}<clipPath id="tc{i}"><rect x="1" y="1" width="{tw-2}" height="{th-2}" rx="16"/></clipPath></defs>',
            f'<g class="fb" {anim("swing", 1.0, s)}>',
            f'<rect x="1" y="1" width="{tw-2}" height="{th-2}" rx="16" fill="{t["bg"]}" stroke="{t["line2"]}"/>',
            f'<rect x="1" y="1" width="{tw-2}" height="5" fill="{c}" clip-path="url(#tc{i})"/>',
            f'<circle cx="{tw-26}" cy="30" r="5" fill="{c}"/>',
            f'<circle class="fb" cx="{tw-26}" cy="30" r="5" fill="none" stroke="{c}" opacity="0" '
            f'style="animation:ring 2.8s ease-out {s + 1:.2f}s infinite"/>',
            f'<text x="20" y="35" class="mono mb up" font-size="11" fill="{c}">0{i+1} / {e(w_["label"])}</text>',
            countup(18, 112, n, s + .55, f'class="serif" font-size="64" fill="{t["fg"]}"'),
            f'<text x="20" y="136" class="mono up" font-size="9.5" fill="{t["muted"]}">{e(w_["noun"])}</text>',
            f'<line x1="20" y1="154" x2="{tw-20}" y2="154" stroke="{t["line"]}"/>',
            f'<text x="20" y="180" class="sans b" font-size="13.5" fill="{t["fg"]}">{e(w_["flagship"])}</text>',
            f'<text x="20" y="200" class="mono" font-size="9.5" fill="{t["muted"]}">{e(w_["sub"])}</text>',
            f'<text x="{tw-24}" y="{th-18}" class="sans" font-size="17" fill="{c}" style="animation:nudge 1.8s ease-in-out {s+1.2:.2f}s infinite">↗</text>',
            f'<g clip-path="url(#tc{i})" opacity=".18">{sh}</g>', '</g>']
    return svg(tw, th, t, ["serif", "sans-b", "mono", "mono-b"], "".join(body),
               f"{w_['label']}: {n} {w_['noun']}. Flagship: {w_['flagship']}.", frame=False)


def project(t, i, p) -> str:
    s = START["projects"] + i * .12
    c = t.get(p["world"], t["accent"])
    pw, ph = 410, 200
    body = [f'<g {anim("rise", .7, s)}>',
            f'<circle cx="28" cy="34" r="4" fill="{c}"/>',
            f'<text x="40" y="38" class="mono mb up" font-size="10.5" fill="{c}">case study · {e(p["world"])}</text>',
            f'<text x="{pw-26}" y="40" class="sans" font-size="17" fill="{t["muted"]}" text-anchor="middle" '
            f'style="animation:nudge 1.8s ease-in-out {s+1:.2f}s infinite">↗</text>',
            f'<text x="24" y="80" class="serif" font-size="30" fill="{t["fg"]}">{e(p["title"])}</text>']
    for j, line in enumerate(wrap(p["blurb"], 54)[:2]):
        body.append(f'<text x="24" y="{108 + j*19}" class="sans" font-size="13.5" fill="{t["soft"]}">{e(line)}</text>')
    x = 24
    for chip in p["stack"]:
        cw = 7 * len(chip) + 16
        if x + cw > pw - 20:
            break
        body.append(f'<rect x="{x}" y="156" width="{cw}" height="22" rx="11" fill="none" stroke="{t["line2"]}"/>'
                    f'<text x="{x + cw/2}" y="171" text-anchor="middle" class="mono" font-size="10.5" fill="{t["soft"]}">{e(chip)}</text>')
        x += cw + 6
    body.append("</g>")
    return svg(pw, ph, t, ["serif", "sans", "mono", "mono-b"], "".join(body), f"{p['title']}: {p['blurb']}")


def recognition(t) -> str:
    s = START["recognition"]
    cw = (W - 72) / 4
    body = []
    for i, r in enumerate(RECOGNITION):
        x = 36 + i * cw
        d = s + i * .12
        if i:
            body.append(f'<line x1="{x - 14}" y1="34" x2="{x - 14}" y2="136" stroke="{t["line"]}"/>')
        if r["n"] is None:
            body.append(f'<text x="{x}" y="88" class="serif" font-size="48" fill="{t["fg"]}" {anim("rise", .6, d)}>{e(r["text"])}</text>')
        else:
            body.append(countup(x, 88, r["n"], d, f'class="serif" font-size="48" fill="{t["fg"]}"', r.get("suffix", ""), 14, .7))
        body.append(f'<g {anim("fade", .5, d + .2)}><text x="{x}" y="114" class="sans b" font-size="13" fill="{t["fg"]}">{e(r["label"])}</text>')
        if r.get("note"):
            body.append(f'<text x="{x}" y="133" class="mono" font-size="9.5" fill="{t["muted"]}">{e(r["note"])}</text>')
        body.append("</g>")
    return svg(W, 166, t, ["serif", "sans-b", "mono"], "".join(body),
               "Recognition: " + "; ".join(f'{r.get("n") or r.get("text")}{r.get("suffix", "")} {r["label"]}' for r in RECOGNITION))


def stack(t) -> str:
    s = START["stack"]
    body = [f'<text x="36" y="44" class="mono up" font-size="10.5" fill="{t["muted"]}" {anim("fade", .5, s)}>engineering stack</text>']
    y = 76
    k = 0
    for gi, (group, items) in enumerate(STACK.items()):
        body.append(f'<text x="36" y="{y + 15}" class="mono mb up" font-size="10" fill="{t["fg"]}" {anim("fade", .4, s + gi*.08)}>{e(group)}</text>')
        x = 150
        for it in items:
            cw = 7.2 * len(it) + 20
            body.append(f'<g {anim("rise", .45, s + .15 + k*.025)}><rect x="{x}" y="{y}" width="{cw}" height="24" rx="12" fill="{t["bg2"]}" '
                        f'stroke="{t["line"]}"/><text x="{x + cw/2}" y="{y + 16}" text-anchor="middle" class="mono" font-size="11" '
                        f'fill="{t["soft"]}">{e(it)}</text></g>')
            x += cw + 7
            k += 1
        y += 36
    return svg(W, y + 18, t, ["mono", "mono-b"], "".join(body),
               "Engineering stack. " + " ".join(f"{g}: {', '.join(v)}." for g, v in STACK.items()))


def experience(t) -> str:
    s = START["experience"]
    body = [f'<text x="36" y="44" class="mono up" font-size="10.5" fill="{t["muted"]}" {anim("fade", .5, s)}>experience</text>']
    y = 84
    for i, x_ in enumerate(EXPERIENCE):
        d = s + .1 + i * .12
        dot = t["accent"] if x_["when"] == "now" else t["line2"]
        body.append(f'<g {anim("rise", .6, d)}>')
        if i < len(EXPERIENCE) - 1:
            body.append(f'<line x1="42" y1="{y + 4}" x2="42" y2="{y + 64}" stroke="{t["line2"]}"/>')
        body.append(f'<circle cx="42" cy="{y - 4}" r="5" fill="{dot}"/>')
        if x_["when"] == "now":
            body.append(f'<circle class="fb" cx="42" cy="{y - 4}" r="5" fill="none" stroke="{dot}" opacity="0" '
                        f'style="animation:ring 2.4s ease-out {d + .8:.2f}s infinite"/>')
        body.append(f'<text x="64" y="{y + 2}" class="serif" font-size="24" fill="{t["fg"]}">{e(x_["org"])}'
                    f'<tspan class="sans" font-size="13.5" fill="{t["soft"]}" dx="12">{e(x_["role"])}</tspan></text>')
        if x_["when"]:
            body.append(f'<text x="{W - 36}" y="{y}" text-anchor="end" class="mono up" font-size="10" '
                        f'fill="{t["accent"] if x_["when"] == "now" else t["muted"]}">{e(x_["when"])}</text>')
        body.append(f'<text x="64" y="{y + 24}" class="mono" font-size="10.5" fill="{t["muted"]}">{e(x_["what"])}</text></g>')
        y += 68
    return svg(W, y - 10, t, ["serif", "sans", "mono"], "".join(body),
               "Experience. " + " ".join(f"{x['org']}, {x['role']}{', ' + x['when'] if x['when'] else ''}." for x in EXPERIENCE))


def main() -> None:
    for name, t in THEMES.items():
        out = ROOT / "cards" / name
        out.mkdir(parents=True, exist_ok=True)
        files = {"hero.svg": hero(t), "graph.svg": graph(t), "activity.svg": activity(t), "recognition.svg": recognition(t),
                 "stack.svg": stack(t), "experience.svg": experience(t)}
        for i, w_ in enumerate(WORLDS):
            files[f"tile-{w_['key']}.svg"] = tile(t, i, w_)
        for i, p in enumerate(PROJECTS):
            files[f"project-{p['slug']}.svg"] = project(t, i, p)
        for f, content in files.items():
            (out / f).write_text(content, encoding="utf-8")
    print(f"rendered {len(files)} cards x {len(THEMES)} themes{' (static)' if STATIC else ''}: "
          f"{TOTAL} contributions, {ACTIVE} active days, streak {CUR_STREAK}/{LONG_STREAK}")


if __name__ == "__main__":
    main()
