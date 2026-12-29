"""Draws the profile cards from stats.json. Each card is a standalone SVG, with a -phone version for narrow screens."""
import base64, datetime as dt, json, math
from html import escape

S = json.load(open("stats.json"))
BG, PANEL, LINE, INK, DIM = "#10182c", "#19243d", "#2b3a5c", "#f0f4fb", "#a3b2cc"
AI, HAND = "#ee6440", "#3b8fe0"                       # coral = with Claude, blue = no Claude tag
METAL = [("bronze", "#c17c48"), ("silver", "#b4c0d2"), ("gold", "#e9bd4f")]
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FONT = {n: base64.b64encode(open(f"fonts/{n}.woff2", "rb").read()).decode() for n in ("display", "text", "mono")}
date = lambda s: (lambda d: f"{d.day} {MON[d.month-1]}")(dt.date.fromisoformat(s))

def mix(c, k, to=BG):
    return "#" + "".join(f"{round(int(c[i:i+2], 16)*k + int(to[i:i+2], 16)*(1-k)):02x}" for i in (1, 3, 5))

def txt(x, y, s, size=16, c=INK, f="t", a="start"):
    return f'<text class="{f}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" text-anchor="{a}">{escape(str(s))}</text>'

def rect(x, y, w, h, c, r=0, more=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{c}" {more}/>'

def packet(path, colour, secs, delay, size=7):
    return f'<rect class="pk" x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="1.5" fill="{colour}"><animateMotion path="{path}" dur="{secs}s" begin="{-delay}s" repeatCount="indefinite"/></rect>'

def card(name, w, h, body, alt):
    open(f"assets/{name}.svg", "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(alt)}">
<style>@font-face{{font-family:D;src:url(data:font/woff2;base64,{FONT["display"]})}}@font-face{{font-family:T;src:url(data:font/woff2;base64,{FONT["text"]})}}@font-face{{font-family:M;src:url(data:font/woff2;base64,{FONT["mono"]})}}
.d{{font-family:D,sans-serif}}.t{{font-family:T,sans-serif}}.m{{font-family:M,monospace}}
.pu{{animation:pu 3.6s ease-in-out infinite}}@keyframes pu{{50%{{opacity:.25}}}}
@media(prefers-reduced-motion:reduce){{.pu{{animation:none}}.pk{{display:none}}}}</style>
<pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r="1" fill="{LINE}"/></pattern>
<clipPath id="card"><rect width="{w}" height="{h}" rx="12"/></clipPath><g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#dots)" opacity=".7"/>
{body}</g></svg>''')

def both(name, draw, alt):
    for phone in (False, True):
        w, h, body = draw(phone)
        card(name + ("-phone" if phone else ""), w, h, body, alt)

def key(x, y, gap=118):
    return "".join(rect(x+i*gap, y-11, 12, 12, c, 2) + txt(x+i*gap+19, y, s, 15, DIM) for i, (c, s) in enumerate([(AI, "with Claude"), (HAND, "no Claude tag")]))

def lakehouse(cx, cy, u):
    """Three isometric table layers with a small network on top. (cx, cy) is the front corner of the lowest layer."""
    N, T, GAP = 5, u*.55, u*2.55
    P = lambda x, y, z: (cx + (x-y)*u*.9, cy + (x+y-2*N)*u*.46 - z)
    poly = lambda pts, c, more="": f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{c}" {more}/>'
    o = ""
    for k, (name, c) in enumerate(METAL):
        z = k*GAP
        o += poly([P(0, N, z), P(N, N, z), P(N, N, z-T), P(0, N, z-T)], mix(c, .5)) + poly([P(N, N, z), P(N, 0, z), P(N, 0, z-T), P(N, N, z-T)], mix(c, .34))
        o += poly([P(0, 0, z), P(N, 0, z), P(N, N, z), P(0, N, z)], mix(c, .8))
        for i in range(N):
            for j in range(N):
                e = .09; v = (i*7 + j*11 + k*5) % 6
                keep = k == 2 or v > (1 if k == 1 else 2)          # layers get more complete on the way up
                o += poly([P(i+e, j+e, z), P(i+1-e, j+e, z), P(i+1-e, j+1-e, z), P(i+e, j+1-e, z)], mix(c, 1, "#ffffff") if keep and v == 5 else c if keep else mix(c, .42), 'class="pu" style="animation-delay:-%.1fs"' % (v*.6) if keep and v == 5 else "")
        x, y = P(N, 0, z-T/2)
        o += f'<path d="M{x+4:.1f} {y:.1f}h{u*.8:.1f}" stroke="{c}" stroke-width="1.5"/>' + txt(x+u*.8+10, y+5, name, 15, c, "m")
    base = 2*GAP
    L = [[P(.5, 4.5, base), P(1.8, 3.2, base), P(3.2, 1.8, base), P(4.5, .5, base)]]
    mid = P(2.5, 2.5, base)
    L += [[(mid[0]+d*u*2.1, mid[1]-u*3.0) for d in (-1, 0, 1)], [(mid[0], mid[1]-u*5.2)]]
    for a, b in zip(L, L[1:]):
        for i, p in enumerate(a):
            for j, q in enumerate(b):
                d = f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"
                o += f'<path d="{d}" stroke="{AI}" stroke-width="1.3" opacity=".55"/>'
                if (i+j) % 2 == 0: o += packet(d, INK, 2.4, i*.7+j*.4, 4)
    for r, row in zip((.22, .32, .55), L):
        o += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{u*r:.1f}" fill="{BG}" stroke="{AI}" stroke-width="2.5"/>' for x, y in row)
    x, y = L[-1][0]
    return o + f'<circle class="pu" cx="{x:.1f}" cy="{y:.1f}" r="{u*.3:.1f}" fill="{AI}"/>'

def hero(phone):
    if phone:
        b = lakehouse(188, 294, 21) + txt(24, 356, "Viren Baria", 44, f="d") + txt(24, 390, "AI data engineer", 23, AI, "d")
        b += txt(24, 424, "I build market-data platforms on AWS and", 18) + txt(24, 448, "Databricks, with Claude in the loop.", 18) + txt(24, 484, "Pehle kuch banao, khoobsurat baad mein banana.", 16, DIM)
        return 420, 510, b
    b = lakehouse(632, 330, 24) + txt(40, 134, "Viren Baria", 60, f="d") + txt(40, 176, "AI data engineer", 28, AI, "d")
    b += txt(40, 222, "I build market-data platforms on AWS and", 19) + txt(40, 249, "Databricks, with Claude in the loop.", 19) + txt(40, 298, "Pehle kuch banao, khoobsurat baad mein banana.", 16, DIM)
    return 840, 360, b

def claude(phone):
    """Commits flow from each project (left) into with / without Claude (right). Band height = commits."""
    w, m = (420, 24) if phone else (840, 40)
    pct, R = round(100*S["ai"]/S["total"]), S["repos"]
    b = txt(m, 58 if phone else 66, f'{S["ai"]} of {S["total"]} commits', 32 if phone else 40, f="d")
    b += txt(m, 86 if phone else 98, f"written or co-written with Claude, {pct}%", 18 if phone else 20, DIM)
    top, k, gap = 122, 236/sum(r[1] for r in R), 22
    x0, x1 = (m+150, w-m-92) if phone else (m+244, w-m-190)
    ai = sum(r[2] for r in R); ya, yh = top+4, top+4+ai*k+44; y = top; flows = boxes = pk = ""
    for i, (name, n, a) in enumerate(R):
        ys = y
        for c, v, sink in ((AI, a, "a"), (HAND, n-a, "h")):
            if not v: continue
            t, yt = v*k, ya if sink == "a" else yh
            xm = (x0+x1)/2
            path = f"M{x0+8} {ys+t/2:.1f}C{xm} {ys+t/2:.1f} {xm} {yt+t/2:.1f} {x1} {yt+t/2:.1f}"
            flows += f'<path d="{path}" fill="none" stroke="{c}" stroke-width="{max(t, 1):.1f}" opacity=".5"/>'
            if t > 8: pk += "".join(packet(path, INK, 5, i*1.1 + j*2.5 + (sink == "h"), 5) for j in (0, 1))
            ys += t
            if sink == "a": ya += t
            else: yh += t
        h = max(n*k, 2)
        boxes += rect(x0, y, 8, h, INK, 1)
        ly = y + h/2 + (6 if n*k > 30 else 10)
        boxes += txt(x0-12, ly-(9 if n*k > 30 else 5), name, 14 if phone else 17, INK, "m" if not phone else "t", "end") + txt(x0-12, ly+(11 if n*k > 30 else 13), f"{n} commits", 14 if phone else 15, DIM, "t", "end")
        y += h + gap
    for lab, v, y0, c in (("with Claude", ai, top+4, AI), ("no Claude tag", sum(r[1]-r[2] for r in R), top+4+ai*k+44, HAND)):
        boxes += rect(x1, y0, 8, v*k, c, 1) + txt(x1+20, y0+v*k/2+2, v, 26 if phone else 34, f="d") + txt(x1+20, y0+v*k/2+22, lab, 13 if phone else 16, DIM)
    return w, round(y+18), b + flows + pk + boxes

def daily(phone):
    w, m = (420, 24) if phone else (840, 40)
    D, W, hr = S["days"], w-2*m, S["hour"]
    facts = [(sum(n > 0 for _, n, _ in D), f"active days of {len(D)}"), (S["streak"], "days in a row, best"), (f'{hr%12 or 12} {"pm" if hr >= 12 else "am"}', "busiest hour, IST")]
    b = txt(m, 50, "Commits per day", 24, f="d") + (key(m, 80) if phone else key(w-m-246, 48))
    fy = 128 if phone else 104
    for i, (v, l) in enumerate(facts):
        x = m + i*(W/3 + (3 if phone else 0))
        b += txt(x, fy, v, 32, f="d") + txt(x, fy+22, l, 13.5 if phone else 16, DIM)
    B, H, top = fy+196, 140, max(n for _, n, _ in D) or 1
    step = W/len(D); bw = step-(1.6 if phone else 3); peak = max(range(len(D)), key=lambda i: D[i][1])
    b += "".join(rect(m+i*step, B-H-4, bw, H+4, PANEL) for i in range(len(D)))
    for i, (d, n, a) in enumerate(D):
        x, h, ha = m+i*step, H*n/top, H*a/top
        if a: b += rect(x, B-ha, bw, ha, AI)
        if n > a: b += rect(x, B-h, bw, max(h-ha-1.5, 1), HAND)
        if i == peak:
            right = i > len(D)*.6
            b += rect(x-86 if right else x+bw+3, B-h-3, 83, 20, BG, 3) + txt(x-6 if right else x+bw+9, B-h+12, f"{n} on {date(d)}", 15, a="end" if right else "start")
        if d[8:] in ("01", "15") or i == 0 and int(d[8:]) in (*range(3, 9), *range(17, 25)): b += txt(x, B+22, date(d), 14, DIM)
    return w, B+76, b + txt(m, B+54, f'Public repositories, updated {date(S["today"])} {S["today"][:4]}', 14, DIM)

def table(name, title, cols, rows, label, colour, alt):
    """A small table preview: name column, value column, and a bar in the cell."""
    b, m = txt(24, 44, title, 20, f="d"), max(v for _, v in rows)
    b += rect(24, 62, 369, 30, PANEL, 4) + txt(36, 82, cols[0], 14, DIM, "m") + txt(381, 82, cols[1], 14, DIM, "m", "end")
    for i, (k, v) in enumerate(rows):
        y = 96 + i*40
        b += rect(24, y, max(369*v/m, 3), 34, mix(colour, .55), 3) + txt(36, y+23, k, 16, f="m") + txt(381, y+23, label(v), 16, f="m", a="end")
    card(name, 417, 276, b, alt)

def years(phone):
    """One node per year, area = commits; years without commits are hollow and joined by dashes."""
    w, m = (420, 24) if phone else (840, 40)
    end = int(S["today"][:4]); ys = list(range(int(min(S["years"])), end+1)); v = [S["years"].get(str(y), 0) for y in ys]
    big = 58 if phone else 92; side = [max(big*math.sqrt(n/max(v)), 11) for n in v]
    a, z = m+side[0]/2, w-m-side[-1]/2; X = [a+i*(z-a)/(len(ys)-1) for i in range(len(ys))]; Y = 142
    b = txt(m, 50, "Run history, commits per year", 24 if not phone else 22, f="d")
    for i in range(len(ys)-1):
        dash = "" if v[i] and v[i+1] else 'stroke-dasharray="3 6"'
        b += f'<path d="M{X[i]:.1f} {Y}H{X[i+1]:.1f}" stroke="{HAND if not dash else DIM}" stroke-width="2" {dash}/>'
    if X[-1] - X[0] > 0: b += packet(f"M{X[0]:.1f} {Y}H{X[-1]:.1f}", INK, 7, 0, 6)
    for i, (x, n, s, yr) in enumerate(zip(X, v, side, ys)):
        c = AI if yr >= 2026 else HAND
        b += rect(x-s/2, Y-s/2, s, s, c if n else BG, 3, "" if n else f'stroke="{DIM}" stroke-width="1.5"')
        if s > 44: b += txt(x, Y+7, n, 17 if phone else 22, "#0d1322", "d", "middle")
        elif n: b += txt(x, Y-s/2-9, n, 16, f="d", a="middle")
        b += txt(x, Y+big/2+26, f"'{yr%100:02d}" if phone else yr, 15, DIM, "m", "middle")
    y = Y+big/2+66
    if phone: b += txt(m, y, "2019: machine learning and computer vision", 16) + txt(m, y+25, "2026: market-data platforms, built with Claude", 16)
    else: b += txt(m, y, "2019: machine learning and computer vision", 17) + txt(w-m, y, "2026: market-data platforms, built with Claude", 17, a="end")
    return w, round(y + (51 if phone else 28)), b

both("hero", hero, "Viren Baria, AI data engineer")
both("claude", claude, "Commits flowing from each project into with Claude and no Claude tag")
both("daily", daily, "Commits per day over the last 60 days")
table("models", "Claude models used", ("model", "commits"), S["models"], str, AI, "Claude models used, by commits")
tot = sum(v for _, v in S["langs"])
table("languages", "Languages", ("language", "share of code"), S["langs"][:4], lambda v: f"{100*v/tot:.0f}%", HAND, "Languages by size of code")
both("years", years, "Commits per year")
