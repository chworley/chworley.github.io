"""
Blooket set (multiple choice): two parallel lines cut by a transversal, drawn
at a random orientation, with two angles shaded. Students pick the
relationship between the two angles from four choices.

Writes q001.png, q002.png, ... and sols.txt. Each line of sols.txt is
    choice1,choice2,choice3,choice4,N
where N (1-4) is the number of the correct choice. The three wrong choices are
picked at random from the other five relationships.

Usage:
    python make_transversal_relationships.py                    # 200 questions into ./transversal_relationships
    python make_transversal_relationships.py --n 500 --out p3 --seed 7

Needs: numpy, matplotlib   (pip install numpy matplotlib)
"""
import argparse
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge

WIDTH, HEIGHT = 900, 675   # every image is this size (pixels)
DPI = 100
GAP = 3.0                  # distance between the parallel lines (drawing units)
INK = "#1d2330"
SHADE = "#2f5fb3"

RELATIONSHIPS = ["alternate interior", "alternate exterior", "same-side interior",
                 "same-side exterior", "corresponding", "vertical"]

# The four angles at an intersection, in the frame where the parallel lines are
# horizontal: region 0 is above the line and on the "right" of the transversal,
# then counterclockwise: 1 above-left, 2 below-left, 3 below-right.
ABOVE = {0: True, 1: True, 2: False, 3: False}
RIGHT = {0: True, 1: False, 2: False, 3: True}


def relationship(p, q):
    """Name of the relationship between angle p and angle q, each (line, region)
    with line 'top' or 'bot'; None if the pair has no name in our list."""
    (lp, rp), (lq, rq) = p, q
    if lp == lq:
        return "vertical" if (rp - rq) % 4 == 2 else None
    if rp == rq:
        return "corresponding"
    def interior(line, r):           # between the two lines
        return (line == "top") != ABOVE[r]
    ip, iq = interior(lp, rp), interior(lq, rq)
    if ip != iq:
        return None
    same_side = RIGHT[rp] == RIGHT[rq]
    if ip:
        return "same-side interior" if same_side else "alternate interior"
    return "same-side exterior" if same_side else "alternate exterior"


SPOTS = [(line, r) for line in ("top", "bot") for r in range(4)]
PAIRS = {rel: [(p, q) for p in SPOTS for q in SPOTS if p < q and relationship(p, q) == rel] for rel in RELATIONSHIPS}


def make_question(rng):
    t = rng.randint(20, 80)                       # acute angle between the lines and the transversal
    tdir = t if rng.random() < 0.5 else 180 - t   # which way the transversal leans
    phi = rng.uniform(0, 360)                     # rotation of the whole picture
    rays = [0, tdir, 180, tdir + 180]
    regions = [(rays[k], rays[k + 1] if k < 3 else 360) for k in range(4)]
    cot = math.cos(math.radians(tdir)) / math.sin(math.radians(tdir))
    P = {"top": (GAP / 2 * cot, GAP / 2), "bot": (-GAP / 2 * cot, -GAP / 2)}
    rel = rng.choice(RELATIONSHIPS)
    pair = list(rng.choice(PAIRS[rel]))
    rng.shuffle(pair)
    wrong = rng.sample([r for r in RELATIONSHIPS if r != rel], 3)
    choices = wrong[:]
    pos = rng.randrange(4)
    choices.insert(pos, rel)
    return dict(tdir=tdir, phi=phi, regions=regions, P=P, pair=pair, rel=rel, choices=choices, correct=pos + 1)


def draw(q, path):
    phi = math.radians(q["phi"])
    c, s = math.cos(phi), math.sin(phi)

    def rot(p):
        return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)

    xs = [q["P"]["top"][0], q["P"]["bot"][0]]
    td = math.radians(q["tdir"])
    u = (math.cos(td), math.sin(td))
    scale = 60.0
    for _ in range(6):       # settle the scale (pixels per unit) and the line lengths together
        reach = 170 / scale
        L0, L1 = min(xs) - reach, max(xs) + reach
        half = (GAP / 2) / math.sin(td) + reach
        segs = [((L0, GAP / 2), (L1, GAP / 2)), ((L0, -GAP / 2), (L1, -GAP / 2)),
                ((-half * u[0], -half * u[1]), (half * u[0], half * u[1]))]
        pts = [rot(p) for seg in segs for p in seg]
        w = max(p[0] for p in pts) - min(p[0] for p in pts)
        h = max(p[1] for p in pts) - min(p[1] for p in pts)
        scale = min((WIDTH - 80) / w, (HEIGHT - 80) / h)
    cx = (max(p[0] for p in pts) + min(p[0] for p in pts)) / 2
    cy = (max(p[1] for p in pts) + min(p[1] for p in pts)) / 2
    px = 1 / scale

    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(cx - WIDTH / 2 * px, cx + WIDTH / 2 * px)
    ax.set_ylim(cy - HEIGHT / 2 * px, cy + HEIGHT / 2 * px)
    ax.set_aspect("equal"); ax.axis("off")
    fig.patch.set_facecolor("white")

    # the two shaded angles (drawn first, so the lines sit on top). Narrow angles
    # get a longer wedge so they are easy to see, but never reach the other line.
    for line, k in q["pair"]:
        a0, a1 = q["regions"][k]
        theta = a1 - a0
        r_px = min(150, max(46, 24 / math.sin(math.radians(theta / 2))))
        r = min(r_px * px, 0.8 * GAP)
        V = rot(q["P"][line])
        ax.add_patch(Wedge(V, r, a0 + q["phi"], a1 + q["phi"], facecolor=SHADE, alpha=0.35, edgecolor="none"))
        ax.add_patch(Wedge(V, r, a0 + q["phi"], a1 + q["phi"], width=None, fill=False, edgecolor=SHADE, lw=2.4))

    for a, b in segs:
        A, B = rot(a), rot(b)
        ax.plot([A[0], B[0]], [A[1], B[1]], color=INK, lw=3.2, solid_capstyle="round")

    # parallel marks: two chevrons on each line, at the end farther from the shaded angles
    def clearance(xend):
        return min(abs(xend - q["P"][line][0]) for line, k in q["pair"])
    right = clearance(L1) >= clearance(L0)
    sgnx = 1 if right else -1
    xend = L1 if right else L0
    for y in (GAP / 2, -GAP / 2):
        for dx in (0, 16):
            tip = (xend - sgnx * (34 - dx) * px, y)
            for sgn in (1, -1):
                A, B = rot(tip), rot((tip[0] - sgnx * 17 * px, y + sgn * 12 * px))
                ax.plot([A[0], B[0]], [A[1], B[1]], color=INK, lw=2.6, solid_capstyle="round")

    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="number of questions")
    ap.add_argument("--out", default="transversal_relationships", help="output folder")
    ap.add_argument("--seed", type=int, default=None, help="random seed (same seed = same set)")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    lines = []
    for i in range(a.n):
        q = make_question(rng)
        draw(q, os.path.join(a.out, "q{:03d}.png".format(i + 1)))
        lines.append(",".join(q["choices"]) + "," + str(q["correct"]))
    with open(os.path.join(a.out, "sols.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", a.n, "questions to", a.out)


if __name__ == "__main__":
    main()
