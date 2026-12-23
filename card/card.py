"""Draws the card at the top of the profile.

    GITHUB_TOKEN=$(gh auth token) python3 card/card.py
    python3 card/card.py --move joyful --say "happy pongal!" --out /tmp/preview

world.py decides what Iris reacts to and iris.py draws it. Standard library only.
"""
import argparse
import base64
import datetime as dt
import html
import json
import os

import iris
import world

HERE = os.path.dirname(os.path.abspath(__file__))
STARS = os.path.join(HERE, "stars.json")   # the total last time, and when it last went up

NAME = "Girin Chutia"
ROLE = "Senior ML Engineer"
FIELDS = "Agentic systems, generative media, computer vision"

W, H = 830, 300
THEMES = {
    "light": dict(paper="#f5f2ec", text="#2a2630", bubble="#ffffff", glow="#f0dcbd"),
    "dark": dict(paper="#17161b", text="#f1ece2", bubble="#322d3d", glow="#6a4d36"),
}


TURN = 5   # seconds each line stays up


def bubble(words, t, i):
    w = len(words) * 7.7 + 30
    return ('<g class="say"%s><path d="M612 70l26 24-4-30z" fill="%s"/><rect x="%.0f" y="38" width="%.0f" height="38" rx="13" fill="%s"/>'
            '<text x="%.0f" y="62" font-size="15" text-anchor="middle" fill="%s">%s</text></g>'
            % (' style="animation-delay:%.1fs" opacity="0"' % (1.2 + i * TURN) if i else "", t["bubble"], 640 - w, w, t["bubble"], 640 - w / 2, t["text"], html.escape(words)))


def taking_turns(count):
    """One bubble at a time. A single line just pops up and stays."""
    pop = "transform:scale(.3);opacity:0"
    if count == 1:
        return ".say{animation:say .4s cubic-bezier(.2,1.5,.4,1) 1.2s both}@keyframes say{from{%s}}" % pop
    turn = 100 / count
    return (".say{animation:say %ds 1.2s infinite backwards}@keyframes say{0%%{%s;animation-timing-function:cubic-bezier(.2,1.5,.4,1)}"
            "%.1f%%,%.1f%%{transform:none;opacity:1}%.1f%%,100%%{%s}}" % (count * TURN, pop, turn * .08, turn * .93, turn * .98, pop))


def card(theme, move, lines):
    t = THEMES[theme]
    with open(os.path.join(HERE, "bricolage.woff2"), "rb") as f:
        font = base64.b64encode(f.read()).decode()
    label = "%s, %s. %s. Iris, a small robot, says: %s" % (NAME, ROLE, FIELDS, " ".join(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(label)}">
<style>
@font-face{{font-family:Bricolage;font-weight:200 800;src:url(data:font/woff2;base64,{font}) format("woff2")}}
text{{font-family:Bricolage,"Helvetica Neue",Arial,sans-serif;font-weight:500}}
.say{{transform-origin:634px 80px}}{taking_turns(len(lines))}
{iris.css(move)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{iris.defs()}
<radialGradient id="glow"><stop stop-color="{t["glow"]}" stop-opacity=".6"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{t["paper"]}"/>
<ellipse cx="712" cy="190" rx="260" ry="190" fill="url(#glow)"/>
<text x="42" y="140" style="font-weight:700" font-size="56" letter-spacing="-1.8" fill="{t["text"]}">{NAME}</text>
<text x="44" y="184" font-size="20" fill="{t["text"]}">{ROLE}</text>
<text x="44" y="212" font-size="16" fill="{t["text"]}" opacity=".62">{FIELDS}</text>
<g transform="translate(710 242)">{iris.draw(move)}</g>
{"".join(bubble(words, t, i) for i, words in enumerate(lines))}
</g>
</svg>
'''


def main():
    args = argparse.ArgumentParser(description="Draw the profile card.")
    args.add_argument("--user", default="GirinChutia")
    args.add_argument("--out", default=HERE)
    args.add_argument("--move", choices=iris.MOVES, help="try a move, without asking GitHub")
    args.add_argument("--say", nargs="+", default=["hi, i'm Iris."], help="what Iris says with --move")
    args = args.parse_args()
    if args.move:
        move, lines = args.move, args.say
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("set GITHUB_TOKEN, or use --move")
        now = dt.datetime.now(world.INDIA)
        found = world.ask(args.user, token, now)
        before = {}
        if os.path.exists(STARS):
            with open(STARS, encoding="utf-8") as f:
                before = json.load(f)
        stars = world.count_stars(found, args.user, before, now, token)
        move, headline = world.react(found, args.user, stars, now)
        lines = [headline] + ([] if world.festival(now.date()) else list(world.facts(found)))   # festivals need no numbers
        if args.out == HERE:
            with open(STARS, "w", encoding="utf-8") as f:
                f.write(json.dumps(stars) + "\n")
    os.makedirs(args.out, exist_ok=True)
    for theme in THEMES:
        with open(os.path.join(args.out, "card-%s.svg" % theme), "w", encoding="utf-8") as f:
            f.write(card(theme, move, lines))
    print("%s: %s" % (move, " / ".join(lines)))


if __name__ == "__main__":
    main()
