"""Render the README cards from data/github.json (public repos) and the content lists below into cards/dark/*.svg and cards/light/*.svg.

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
TAGLINE = ["I take AI from research idea to running system:",
           "video pipelines, LLM agents and robots that ship."]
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
    {"n": 4, "suffix": "×", "label": "hackathon wins", "note": "IIT BHU Eco · Unplugged 2.0"},
    {"n": None, "text": "9.34", "label": "CGPA, B.Tech IoT", "note": "KL University · 2022–2026"},
    {"n": 3, "suffix": "", "label": "certifications", "note": "Claude · AI Fluency · OCI"},
    {"n": None, "text": "Press", "label": "newspaper & TV features", "note": "Luna · LoRa street lighting"},
]

STACK = OrderedDict([
    ("Languages", ["Python", "C++", "Java", "JavaScript", "TypeScript", "Dart", "SQL"]),
    ("GenAI", ["LLMs", "RAG", "AI Agents", "LangChain", "Hugging Face", "LLM Evaluation"]),
    ("Vision / ML", ["PyTorch", "TensorFlow", "OpenCV", "YOLO", "Pose Estimation", "FFmpeg"]),
    ("Web", ["React", "Next.js", "Node.js", "Express", "FastAPI", "Spring Boot"]),
    ("Cloud / Data", ["AWS", "Oracle Cloud", "Docker", "PostgreSQL", "MySQL", "MongoDB"]),
    ("IoT / Robots", ["ESP32", "Arduino", "Raspberry Pi", "MQTT", "LoRa", "ESP-NOW", "Servos"]),
])

EXPERIENCE = [
    {"org": "PerceptOV Labs", "role": "Forward Deployed AI Engineer", "when": "now",
     "what": "AI video processing, data annotation and QC pipelines"},
    {"org": "Cognizant", "role": "Full Stack Engineer Intern", "when": "Apr – Aug 2026",
     "what": "Built ReleasePilot: Spring Cloud gateway, Eureka, JWT/RBAC, Resilience4j"},
    {"org": "Mindrift", "role": "AI Data Annotator", "when": "Jan – Dec 2025",
     "what": "Training data for AI models"},
    {"org": "Outlier AI", "role": "LLM Evaluation & Prompt Engineer", "when": "Oct 2024 – Jun 2025",
     "what": "Evaluating model outputs in human-in-the-loop workflows"},
    {"org": "Sky Trade", "role": "Blockchain & Full-Stack Intern", "when": "Nov – Dec 2024",
     "what": "Blockchain and full-stack development"},
    {"org": "Webacy", "role": "Web3 Security Data Analyst", "when": "Aug – Oct 2024",
     "what": "Web3 security data analysis"},
]

# The forward-deployed loop from icrohan.github.io (#approach).
SHIP = [("Understand", "the people"), ("Constraints", "latency · cost"), ("Design", "end to end"), ("AI pipeline", "ML · LLM · CV"),
        ("Product", "UI + API"), ("Integrate", "models · infra"), ("Real data", "messy inputs"), ("Evaluate", "human review"),
        ("Deploy", "and iterate")]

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
START = {"hero": 0.0, "ship": 0.8, "tiles": 1.6, "projects": 2.2, "experience": 2.6, "recognition": 3.0, "stack": 3.3}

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


# ---------------------------------------------------------------- data

REPOS = {r["name"]: r for r in DATA["repos"] if not r["fork"]}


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
             ("", "@ perceptov labs"), ("$", "ls ./worlds"), ("w", ""), ("$", "cat record.txt"), ("", "4× hackathon winner"),
             ("", "press & TV · CGPA 9.34")]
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


def ship(t) -> str:
    """The forward-deployed loop: nine steps joined by a line that draws itself, with a pulse that keeps travelling along it."""
    s = START["ship"]
    n = len(SHIP)
    x0, x1, ly = 64, W - 64, 132
    step = (x1 - x0) / (n - 1)
    css = (f"@keyframes draw{{from{{stroke-dashoffset:{x1 - x0}}}to{{stroke-dashoffset:0}}}}"
           f"@keyframes travel{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:1}}92%{{opacity:1}}"
           f"100%{{transform:translateX({x1 - x0}px);opacity:0}}}}")
    body = [f'<g {anim("rise", .7, s)}><text x="36" y="44" class="mono up" font-size="10.5" fill="{t["muted"]}">how I ship · forward deployed</text>'
            f'<text x="36" y="82" class="serif" font-size="32" fill="{t["fg"]}">From problem '
            f'<tspan class="it" fill="{t["accent"]}">to production.</tspan></text></g>',
            f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="{t["line2"]}" stroke-width="2"/>',
            f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="{t["accent"]}" stroke-width="2" stroke-dasharray="{x1 - x0}" '
            f'style="animation:draw 1.6s cubic-bezier(.6,0,.2,1) {s + .3:.2f}s both"/>',
            f'<circle cx="{x0}" cy="{ly}" r="4" fill="{t["accent"]}" opacity="0" '
            f'style="animation:travel 3.2s ease-in-out {s + 2.2:.2f}s infinite"/>']
    for i, (head, sub) in enumerate(SHIP):
        x = x0 + i * step
        d = s + .3 + 1.6 * i / (n - 1)
        last = i == n - 1
        body.append(f'<g class="fb" style="animation:pop .45s cubic-bezier(.2,.8,.2,1) {d:.2f}s both">'
                    f'<circle cx="{x}" cy="{ly}" r="15" fill="{t["accent"] if last else t["bg"]}" stroke="{t["accent"]}" stroke-width="1.5"/>'
                    f'<text x="{x}" y="{ly + 4}" text-anchor="middle" class="mono mb" font-size="10.5" '
                    f'fill="{t["bg"] if last else t["accent"]}">{i + 1:02d}</text></g>')
        body.append(f'<g {anim("rise", .5, d + .1)}><text x="{x}" y="{ly + 38}" text-anchor="middle" class="sans b" font-size="12" '
                    f'fill="{t["fg"]}">{e(head)}</text><text x="{x}" y="{ly + 55}" text-anchor="middle" class="mono" font-size="9" '
                    f'fill="{t["muted"]}">{e(sub)}</text></g>')
    return svg(W, 212, t, ["serif", "serif-i", "sans-b", "mono", "mono-b"], "".join(body),
               "How I ship, from problem to production: " + ", ".join(h for h, _ in SHIP) + ".", css)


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
            body.append(f'<line x1="42" y1="{y + 4}" x2="42" y2="{y + 56}" stroke="{t["line2"]}"/>')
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
        y += 60
    return svg(W, y - 4, t, ["serif", "sans", "mono"], "".join(body),
               "Experience. " + " ".join(f"{x['org']}, {x['role']}{', ' + x['when'] if x['when'] else ''}." for x in EXPERIENCE))


def main() -> None:
    for name, t in THEMES.items():
        out = ROOT / "cards" / name
        out.mkdir(parents=True, exist_ok=True)
        files = {"hero.svg": hero(t), "ship.svg": ship(t), "recognition.svg": recognition(t),
                 "stack.svg": stack(t), "experience.svg": experience(t)}
        for i, w_ in enumerate(WORLDS):
            files[f"tile-{w_['key']}.svg"] = tile(t, i, w_)
        for i, p in enumerate(PROJECTS):
            files[f"project-{p['slug']}.svg"] = project(t, i, p)
        for f, content in files.items():
            (out / f).write_text(content, encoding="utf-8")
    print(f"rendered {len(files)} cards x {len(THEMES)} themes{' (static)' if STATIC else ''}")


if __name__ == "__main__":
    main()
