"""Iris, the small screen-faced companion on the card, and its four moves.

An SVG in a README can't run 3D or scripts, so the body is a stack of thin slices. Each slice
knows its depth, and the keyframes worked out here shift and narrow it the way a turn would.
With animation off, every move rests in a pose that still makes sense.
"""
from math import cos, radians, sin, sqrt

LIGHT, MID, DARK = "#f6e9d5", "#e2c9a6", "#bd9a73"      # the shell, in oat latte
SCREEN = "#4a352b", "#2f211b"
FACE, BLUSH, FEET = "#ffeccf", "#f79a7e", "#a07f5c"
CONFETTI = "#f2a672", "#ffd46a", "#8fb3d9", "#f79a9a", "#a9c99a"
DEPTH, SLICES = 34, 21     # half the body's depth, and how many slices make it

# ---------------------------------------------------------------- the four moves

# turns, tips and rolls are in degrees, lift is height off the ground: lists of (second, value).
# hands are (across, down, forward) from the middle of the body. "then" is the second face.
MOVES = {
    "chill": dict(
        seconds=10, hands=((-78, 36, 18), (78, 36, 18)), blush=.45,
        face=dict(size=.95, mouth="soft"), then=dict(eyes="happy", mouth="soft"),
        turn=[(0, 0), (2, -16), (3, -16), (5.2, 14), (6, 14), (7.2, 0), (10, 0)],
        roll=[(0, 0), (2, -3), (3, -3), (5.2, 3), (6, 3), (7.2, -2), (8.8, -2), (10, 0)],
        stretch=[(0, 1), (1.7, 1.02), (3.3, 1), (5, 1.02), (6.7, 1), (8.3, 1.02), (10, 1)],
        css="""
.hand0{animation:wave 10s 1.5s ease-in-out infinite}@keyframes wave{0%,66%,90%,100%{transform:none}72%,82%{transform:translate(-8px,-52px) rotate(-14deg)}77%,86%{transform:translate(-8px,-52px) rotate(12deg)}}
.first{animation:first 10s 1.5s step-end infinite}@keyframes first{0%,88%{opacity:1}71%{opacity:0}}
.then{animation:then 10s 1.5s step-end infinite}@keyframes then{0%,88%{opacity:0}71%{opacity:1}}"""),
    "confident": dict(
        seconds=9, hands=((-88, 2, 20), (66, 30, 38)), blush=.3, thumb=True,
        face=dict(size=1.08, eyes="wink", mouth="grin", look=(-1, 0)), then=dict(size=1.08, mouth="grin", look=(-1, 0)),
        tip=[(0, 0), (.5, -10), (1.6, 360), (2.2, 360), (2.6, 350), (8, 350), (8.7, 360), (9, 360)],
        lift=[(0, 0), (.5, 0), (1.05, 46), (1.6, 0), (9, 0)],
        roll=[(0, 0), (2.1, 0), (2.6, -4), (4, -4), (4.6, 0), (5.8, 0), (6.2, -4), (6.9, -4), (7.5, 0), (9, 0)],
        stretch=[(0, 1), (.45, .86), (.7, 1.06), (1.5, 1.02), (1.72, .88), (2.1, 1), (2.6, 1.04), (8, 1.04), (8.7, 1), (9, 1)],
        css="""
.hand0{animation:thumb 9s 1.5s ease-in-out infinite backwards}@keyframes thumb{0%,22%,100%{transform:translate(8px,28px)}28%{transform:translate(-3px,-12px) scale(1.3)}33%,62%,74%,90%{transform:none}68%{transform:translate(-2px,-8px) scale(1.14)}}
.wake,.blink{animation:none}
.first{animation:first 9s 1.5s step-end infinite backwards}@keyframes first{0%,42%,76%{opacity:0}27%,66%{opacity:1}}
.then{animation:then 9s 1.5s step-end infinite backwards}@keyframes then{0%,42%,76%{opacity:1}27%,66%{opacity:0}}"""),
    "joyful": dict(
        seconds=6, hands=((-82, -26, 40), (82, -26, 40)), blush=.75, confetti=True,
        face=dict(eyes="happy", mouth="open"),
        turn=[(0, 0), (.5, -26), (1, 26), (1.5, -26), (2, 0), (3.6, 0), (4.6, 360), (6, 360)],
        lift=[(0, 0), (.25, 9), (.5, 0), (.75, 9), (1, 0), (1.25, 9), (1.5, 0), (2, 0), (2.35, 5), (2.65, 0), (2.95, 5), (3.3, 0),
              (3.6, 0), (4.1, 32), (4.6, 0), (6, 0)],
        roll=[(0, 0), (.5, -9), (1, 9), (1.5, -9), (2, 0), (4.7, 0), (5.1, 5), (5.5, -5), (6, 0)],
        stretch=[(0, 1), (3.3, 1), (3.6, .88), (3.85, 1.05), (4.5, 1.03), (4.7, .9), (5, 1), (6, 1)],
        css="""
.hand0{animation:clap0 6s 1.5s ease-in-out infinite}.hand1{animation:clap1 6s 1.5s ease-in-out infinite}
@keyframes clap0{0%,8%,24%,100%{transform:none}16%{transform:translateY(-14px)}34%,44%,54%{transform:translate(68px,58px) rotate(12deg)}39%,49%{transform:translate(42px,54px)}62%{transform:translateY(24px)}68%,88%{transform:translate(-3px,-22px) rotate(-10deg)}78%{transform:translate(-3px,-14px) rotate(12deg)}}
@keyframes clap1{0%,16%,100%{transform:none}8%,24%{transform:translateY(-14px)}34%,44%,54%{transform:translate(-68px,58px) rotate(-12deg)}39%,49%{transform:translate(-42px,54px)}62%{transform:translateY(24px)}68%,88%{transform:translate(3px,-22px) rotate(10deg)}78%{transform:translate(3px,-14px) rotate(-12deg)}}
.bit{animation:bit 6s 1.5s infinite}@keyframes bit{0%,64%{transform:translate(var(--dx),var(--dy)) scale(.1);opacity:0;animation-timing-function:cubic-bezier(.1,.7,.3,1)}76%{transform:none;opacity:1;animation-timing-function:ease-in}96%,100%{transform:translateY(34px) rotate(120deg);opacity:0}}"""),
    "excited": dict(
        seconds=8, hands=((-86, -30, 14), (86, -30, 14)), blush=.55,
        face=dict(size=1.24, mouth="open", look=(0, -3)),
        turn=[(0, 0), (.55, -14), (1.55, 360), (8, 360)],
        lift=[(0, 0), (.55, 0), (1, 34), (1.5, 0), (8, 0)],
        stretch=[(0, 1), (.5, .88), (.75, 1.06), (1.4, 1.03), (1.6, .9), (1.95, 1), (8, 1)],
        css="""
.hand0{animation:shake .5s ease-in-out infinite alternate}.hand1{animation:shake .5s ease-in-out infinite alternate-reverse}@keyframes shake{from{transform:translateY(-6px) rotate(-8deg)}to{transform:translateY(5px) rotate(8deg)}}"""),
}

ALIVE = """
.breath{transform-origin:0 -8px;animation:breath 4.6s ease-in-out infinite}@keyframes breath{50%{transform:scale(1.014,.982)}}
.blink{transform-origin:0 -74px;animation:blink 5.1s 2s infinite}@keyframes blink{0%,42%,46%,100%{transform:none}44%{transform:scaleY(.08)}}
.wake{transform-origin:0 -74px;animation:wake .7s .5s cubic-bezier(.3,1.5,.5,1) backwards}@keyframes wake{0%{transform:scaleY(.06)}40%{transform:scaleY(.4)}60%{transform:scaleY(.1)}}
.body{transform-origin:0 0}.shadow{transform-origin:0 1px}
"""

# ---------------------------------------------------------------- motion


def num(v):
    return ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) > 5e-4 else "0"


def at(keys, t):
    """The value at second t, easing from one key to the next."""
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            return x + (y - x) * u * u * (3 - 2 * u)
    return keys[-1][1]


def samples(move):
    """(second, turn, tip, lift, roll, stretch), closely while Iris moves and not at all while it rests."""
    last = move["seconds"] * 20
    still = {"stretch": 1}
    names = "turn", "tip", "lift", "roll", "stretch"
    rows = [[at(move[n], i / 20) if n in move else still.get(n, 0) for n in names] for i in range(last + 1)]
    close = 1.2, 1.2, .35, .35, .004

    def straight(a, b):
        """Would going straight from row a to row b look the same?"""
        return all(abs(rows[m][q] - (rows[a][q] + (rows[b][q] - rows[a][q]) * (m - a) / (b - a))) <= close[q]
                   for m in range(a + 1, b) for q in range(5)) and max(abs(rows[b][q] - rows[a][q]) for q in (0, 1)) <= 20

    keep = [0]
    for i in range(2, last + 1):
        if not straight(keep[-1], i):
            keep.append(i - 1)
    return [(i / 20, *rows[i]) for i in keep + [last]]


def thick(v):
    return max(abs(v), .085)   # side-on, a slice keeps enough thickness to meet the next one


def motion(move):
    """The keyframes that turn the slices, hands and feet as one solid body."""
    smooth = {name: "" for name in ("slice", "foot", "body", "shadow", "hand")}
    steps = {}

    def step(name, when, value):
        """Only note the moments when something changes sides."""
        changes = steps.setdefault(name, [])
        if not changes or changes[-1][1] != value:
            changes.append((when, value))

    for t, turn, tip, lift, roll, stretch in samples(move):
        ct, st, cp, sp = cos(radians(turn)), sin(radians(turn)), cos(radians(tip)), sin(radians(tip))
        when = num(t / move["seconds"] * 100) + "%"
        near = "(1 + var(--z)*%s)" % num(ct * cp / 520)
        smooth["slice"] += "%s{transform:translate(calc(var(--z)*%spx),calc(var(--z)*%spx)) scale(calc(%s*%s),calc(%s*%s))}" % (
            when, num(st), num(ct * sp), num(thick(ct)), near, num(thick(cp)), near)
        smooth["foot"] += "%s{transform:translate(calc(var(--x)*%spx),%spx)}" % (when, num(ct), num(61 * cp))
        smooth["body"] += "%s{transform:translateY(%spx) rotate(%sdeg) scale(%s,%s)}" % (when, num(-lift), num(roll), num(2 - stretch), num(stretch))
        smooth["shadow"] += "%s{transform:scale(%s);opacity:%s}" % (when, num(1 - lift / 160), num(1 - lift / 110))
        smooth["hand"] += ("%s{transform:translate(calc(var(--x)*%spx + var(--z)*%spx),calc(var(--y)*%spx + var(--z)*%spx - var(--x)*%spx))}"
                           % (when, num(ct), num(st), num(cp), num(ct * sp), num(st * sp)))
        for i, (x, y, z) in enumerate(move["hands"]):
            step("near%d" % i, when, "opacity:%d" % ((z * ct - x * st) * cp - y * sp > 0))
        facing = ct * cp > 0
        step("front", when, "visibility:" + ("visible" if facing else "hidden"))
        step("back", when, "visibility:" + ("hidden" if facing else "visible"))
        step("soles", when, "opacity:%d" % (sp < -.02 and cp < .98))
    css = "".join(".%s{animation:%s %ds 1.5s linear infinite}@keyframes %s{%s}" % (n, n, move["seconds"], n, keys) for n, keys in smooth.items())
    for n, changes in steps.items():
        if len(changes) > 1:
            css += ".%s{animation:%s %ds 1.5s step-end infinite}@keyframes %s{%s}" % (
                n, n, move["seconds"], n, "".join("%s{%s}" % change for change in changes))
    return css

# ---------------------------------------------------------------- drawing


def mix(a, b, t):
    return "#" + "".join("%02x" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))


def pillow(y, rx, ry, k=.72):
    """A soft square, centred on 0,y."""
    a, b = rx * k, ry * k
    return "M0 %sC%s %s %s %s %s %sS%s %s 0 %sS%s %s %s %sS%s %s 0 %sz" % tuple(num(v) for v in (
        y - ry, a, y - ry, rx, y - b, rx, y, a, y + ry, y + ry, -rx, y + b, -rx, y, -a, y - ry, y - ry))


def stroke(d, width, colour=FACE):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (d, colour, width)


def expression(size=1, eyes="open", mouth="soft", look=(0, 0)):
    out = ""
    for side in (-1, 1):
        x, y = side * 25 + look[0], look[1] - 74
        if eyes == "happy" or (eyes == "wink" and side > 0):
            out += stroke("M%s %sq11-15 22 0" % (num(x - 11), num(y + 5)), 6.5)
        else:
            out += '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>' % (
                *(num(v) for v in (x - 10.5 * size, y - 15 * size, 21 * size, 30 * size, 10.5 * size)), FACE)
    x, y = look[0] * .8, look[1] * .8 - 50
    if mouth == "soft":
        return out + stroke("M%s %sq8 8 16 0" % (num(x - 8), num(y - 1)), 3.8)
    shape = {"open": (7, "h14q1 0 1 1q-1 9-8 9t-8-9q0-1 1-1z"),
             "grin": (10, "q-1-2 1.5-2q9 1.500 18-3q2.500-1 2.500 1.500q-1 12-11 12.500q-9 0-11-9z")}[mouth]
    return out + '<path d="M%s %s%s" fill="%s"/>' % (num(x - shape[0]), num(y - 1), shape[1], FACE)


def mitten(side, thumb_up):
    if thumb_up:
        thumb = '<ellipse cx="%d" cy="-13" rx="5" ry="8"' % (side * 2)
    else:
        thumb = '<ellipse cx="%d" cy="-7" rx="4.8" ry="6.5" transform="rotate(%d %d -7)"' % (-side * 9, -side * 38, -side * 9)
    return ('%s fill="%s" stroke="%s" stroke-width="1.6"/><ellipse rx="13" ry="12" fill="url(#mitten)" stroke="%s" stroke-width="1.6"/>'
            % (thumb, mix(LIGHT, MID, .5), DARK, DARK))


def hands(move, front):
    """Drawn both behind and in front of the body; the near copy shows while the hand is on this side."""
    out = ""
    for i, (x, y, z) in enumerate(move["hands"]):
        out += '<g%s><g class="hand" style="--x:%s;--y:%s;--z:%s;transform:translate(%spx,%spx)"><g class="hand%d">%s</g></g></g>' % (
            ' class="near%d"' % i if front else "", x, y, z, x, y, i, mitten((-1, 1)[i], move.get("thumb") and i == 0))
    return out


def slice_at(z, art):
    return '<g class="slice" style="--z:%s">%s</g>' % (num(z), art)


def defs():
    out = ('<linearGradient id="screen" x2=".3" y2="1"><stop stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
           '<clipPath id="inside"><path d="%s"/></clipPath>' % (*SCREEN, pillow(-.5, 59, 46.5, .76)))
    glow = '<radialGradient id="%s" cx=".36" cy="%s" r="%s"><stop stop-color="%s"/>%s<stop offset="1" stop-color="%s"/></radialGradient>'
    for i in range(SLICES):   # darker towards the back
        d = .42 * (1 - i / (SLICES - 1))
        out += glow % ("s%d" % i, ".16", 1, mix(LIGHT, DARK, d * .9), '<stop offset=".5" stop-color="%s"/>' % mix(MID, DARK, d), mix(DARK, "#3a2a22", d * .35))
    return "<defs>%s%s</defs>" % (out, glow % ("mitten", ".25", ".9", mix(LIGHT, "#ffffff", .25), "", MID))


def confetti():
    spots = (-104, -120), (-50, -176), (-16, -168), (22, -180), (54, -164), (86, -150), (104, -112), (-116, -84), (108, -76)
    return "".join('<g transform="translate(%d %d) rotate(%d)"><rect class="bit" style="--dx:%.0fpx;--dy:%dpx;animation-delay:%.2fs" '
                   'x="-4" y="-2.5" width="8" height="5" rx="1.8" fill="%s"/></g>'
                   % (x, y, x * 3 % 180, -x * .75, -90 - y, 1.5 + i % 3 * .05, CONFETTI[i % 5]) for i, (x, y) in enumerate(spots))


def draw(name):
    """Iris standing on 0,0."""
    move = MOVES[name]
    shell = pillow(0, 74, 63)
    slices = []
    for i in range(SLICES):
        z = DEPTH * (2 * i / (SLICES - 1) - 1)
        slices.append(slice_at(z, '<path d="%s" transform="scale(%s)" fill="url(#s%d)"/>' % (shell, num(.85 + .15 * sqrt(max(0, 1 - (z / DEPTH) ** 2))), i)))
    look = move["face"].get("look", (0, 0))
    face = "".join('<ellipse cx="%s" cy="%s" rx="7.5" ry="4.5" fill="%s" opacity="%s"/>'
                   % (num(s * 45 + look[0] * .35), num(look[1] * .3 - 52), BLUSH, move["blush"]) for s in (-1, 1))
    face += '<g class="wake"><g class="blink"><g class="first">%s</g></g></g>' % expression(**move["face"])
    if "then" in move:
        face += '<g class="then" opacity="0">%s</g>' % expression(**move["then"])
    front = (slice_at(DEPTH + .5, '<path d="%s" fill="url(#screen)"/>' % pillow(-.5, 59, 46.5, .76))
             + slice_at(DEPTH - 1, '<g clip-path="url(#inside)"><g transform="translate(0 71.5)">%s</g></g>' % face)
             + slice_at(DEPTH + 4, '<g opacity=".14">%s</g>' % stroke("M-42-26q9-10 24-12", 4, "#fff")))
    back = slice_at(-DEPTH - .5, '<circle r="13" fill="%s"/><circle r="8" fill="%s"/>%s' % (DARK, BLUSH, stroke("M-20 28h40M-14 37h28", 4, DARK)))
    feet = "".join('<g class="foot" style="--x:%d;transform:translate(%dpx,61px)"><rect x="-11" y="-13" width="22" height="23" rx="8" fill="%s"/></g>'
                   % (x, x, FEET) for x in (-22, 22))
    return ('%s<g class="shadow"><ellipse cy="1" rx="50" ry="5" fill="#000" opacity=".2"/></g>'
            '<g class="body"><g class="breath"><g transform="translate(0 -71)">%s%s<g class="front">%s%s</g>'
            '<g class="back" visibility="hidden">%s%s</g><g class="soles" opacity="0">%s</g>%s</g></g></g>'
            % (confetti() if move.get("confetti") else "", feet, hands(move, False), "".join(slices), front,
               "".join(reversed(slices)), back, feet, hands(move, True)))


def css(name):
    return ALIVE + motion(MOVES[name]) + MOVES[name]["css"]
