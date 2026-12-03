"""
Blooket set: two parallel lines cut by a transversal, drawn at a random
orientation. One angle is labeled with its measure, another with "?°".
Students type the measure of the "?°" angle.

Writes q001.png, q002.png, ... and sols.txt (one answer per line, in order),
ready for the PyAutoGUI typing-answer uploader.

Usage:
    python make_transversal_angles.py                 # 200 questions into ./transversal_angles
    python make_transversal_angles.py --n 500 --out p1 --seed 7

Needs: numpy, matplotlib   (pip install numpy matplotlib)
"""
import argparse
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

WIDTH, HEIGHT = 900, 675   # every image is this size (pixels), so labels look the same size in Blooket
DPI = 100
PAD_PX = 9            # gap (pixels) between a label and the sides of its angle
ARC_PX = 32           # smallest radius of the angle arcs (pixels)
GAP = 3.0             # distance between the parallel lines
INK = "#1d2330"
QCOLOR = "#2f5fb3"    # color for the "?°" angle


def make_question(rng):
    """Pick the setup. Angles are measured in the 'local' frame where the
    parallel lines are horizontal; the whole picture is rotated afterward."""
    t = rng.randint(20, 80)                       # acute angle between the lines and the transversal
    tdir = t if rng.random() < 0.5 else 180 - t   # which way the transversal leans
    phi = rng.uniform(0, 360)                     # rotation of the whole picture

    # Each intersection has four angle regions, between consecutive rays at
    # local directions 0, tdir, 180, tdir + 180 (degrees).
    rays = [0, tdir, 180, tdir + 180]
    regions = [(rays[k], rays[k + 1] if k < 3 else 360) for k in range(4)]
    # the picture: top line y = +GAP/2, bottom line y = -GAP/2, transversal through the origin
    cot = math.cos(math.radians(tdir)) / math.sin(math.radians(tdir))
    P = {"top": (GAP / 2 * cot, GAP / 2), "bot": (-GAP / 2 * cot, -GAP / 2)}

    # given angle and "?" angle: different spots; usually at different intersections
    spots = [(v, k) for v in ("top", "bot") for k in range(4)]
    given = rng.choice(spots)
    others = [s for s in spots if s != given]
    across = [s for s in others if s[0] != given[0]]
    target = rng.choice(across) if rng.random() < 0.7 else rng.choice(others)

    def measure(spot):
        a0, a1 = regions[spot[1]]
        return a1 - a0
    g = measure(given)
    ans = measure(target)
    return dict(t=t, tdir=tdir, phi=phi, regions=regions, P=P, given=given, target=target, g=g, ans=ans)


_FONT = FontProperties(family="DejaVu Sans", weight="bold")


def text_half_size(text, size=24):
    """Half-width and half-height (pixels) of a bold label, measured from the font."""
    ext = TextPath((0, 0), text, size=size, prop=_FONT).get_extents()
    k = DPI / 72
    return ext.width * k / 2 + 2, max(ext.height, 0.72 * size) * k / 2 + 1


def label_radius_px(a0, a1, phi_deg, text, size=24, arc=True):
    """How far (pixels) from the vertex to put the label along the bisector of
    the angle between rays a0 and a1 (degrees; the picture is turned by phi),
    so the label's box clears both rays, and sits outside the smallest arc."""
    hw, hh = text_half_size(text, size)
    half = math.radians((a1 - a0) / 2)
    r = 0
    for a in (a0, a1):
        b = math.radians(a + phi_deg)
        extent = hw * abs(math.sin(b)) + hh * abs(math.cos(b))     # box size across this ray
        r = max(r, (extent + PAD_PX) / math.sin(half))
    m = math.radians((a0 + a1) / 2 + phi_deg)
    along = hw * abs(math.cos(m)) + hh * abs(math.sin(m))          # box size along the bisector
    return min(260, max(r, (ARC_PX + 6 if arc else 10) + along)), along


def draw(q, path):
    """Draw the picture. q may also set: "marks" (a list of (spot, text, color)
    to label, default the given angle and the ?), "arcs" (False = no arcs),
    and "size" (label font size). Returns False, without saving, if the labels
    would be crowded (touching each other, a line, or the edge)."""
    phi = math.radians(q["phi"])
    c, s = math.cos(phi), math.sin(phi)

    def rot(p):
        return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)

    marked = q.get("marks") or [(q["given"], f"{q['g']}°", INK), (q["target"], "?°", QCOLOR)]
    size = q.get("size", 24)
    arcs = q.get("arcs", True)
    radii = [label_radius_px(q["regions"][k][0], q["regions"][k][1], q["phi"], text, size, arcs)
             for (v, k), text, _ in marked]
    xs = [q["P"]["top"][0], q["P"]["bot"][0]]
    td = math.radians(q["tdir"])
    u = (math.cos(td), math.sin(td))

    # The scale (pixels per unit) depends on how long the lines are, and the
    # lines must reach past the labels, whose distance is set in pixels, so
    # settle both together.
    scale = 60.0
    for _ in range(6):
        reach = 150 / scale
        for ((v, k), _, _), (r_px, _) in zip(marked, radii):
            a0, a1 = q["regions"][k]
            reach = max(reach, r_px / scale * math.cos(math.radians((a1 - a0) / 2)) + 70 / scale)
        L0, L1 = min(xs) - reach, max(xs) + reach
        half = (GAP / 2) / math.sin(td) + reach      # transversal half-length
        segs = [((L0, GAP / 2), (L1, GAP / 2)), ((L0, -GAP / 2), (L1, -GAP / 2)),
                ((-half * u[0], -half * u[1]), (half * u[0], half * u[1]))]
        pts = [rot(p) for seg in segs for p in seg]
        w = max(p[0] for p in pts) - min(p[0] for p in pts)
        h = max(p[1] for p in pts) - min(p[1] for p in pts)
        scale = min((WIDTH - 80) / w, (HEIGHT - 80) / h)
    cx = (max(p[0] for p in pts) + min(p[0] for p in pts)) / 2
    cy = (max(p[1] for p in pts) + min(p[1] for p in pts)) / 2
    xmin, xmax = cx - WIDTH / 2 / scale, cx + WIDTH / 2 / scale
    ymin, ymax = cy - HEIGHT / 2 / scale, cy + HEIGHT / 2 / scale

    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(xmin, xmax); ax.set_ylim(ymin, ymax); ax.set_aspect("equal"); ax.axis("off")
    fig.patch.set_facecolor("white")

    for a, b in segs:
        A, B = rot(a), rot(b)
        ax.plot([A[0], B[0]], [A[1], B[1]], color=INK, lw=3.2, solid_capstyle="round")

    # parallel marks: two chevrons near one end of each parallel line
    px = 1 / scale   # one pixel, in drawing units

    # where each label goes (local frame, before rotating): along the angle's bisector
    labels = []
    for ((v, k), text, col), (r_px, _) in zip(marked, radii):
        a0, a1 = q["regions"][k]
        r = r_px * px
        m = math.radians((a0 + a1) / 2)
        Vx, Vy = q["P"][v]
        labels.append((Vx + r * math.cos(m), Vy + r * math.sin(m)))

    # Reject crowded pictures: labels must not touch each other, any line, or the edge.
    def to_px(p):
        P = rot(p)
        return ((P[0] - xmin) * scale, (P[1] - ymin) * scale)
    boxes = []
    for ((v, k), text, col), (lx, ly) in zip(marked, labels):
        hw, hh = text_half_size(text, size)
        cx, cy = to_px((lx, ly))
        boxes.append((cx - hw - 3, cx + hw + 3, cy - hh - 3, cy + hh + 3))
    for x0, x1, y0, y1 in boxes:
        if x0 < 4 or y0 < 4 or x1 > WIDTH - 4 or y1 > HEIGHT - 4:
            plt.close(fig); return False
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[0] < b[1] + 6 and b[0] < a[1] + 6 and a[2] < b[3] + 6 and b[2] < a[3] + 6:
                plt.close(fig); return False
    for seg in segs:
        A, B = to_px(seg[0]), to_px(seg[1])
        for i in range(301):
            x = A[0] + (B[0] - A[0]) * i / 300; y = A[1] + (B[1] - A[1]) * i / 300
            for x0, x1, y0, y1 in boxes:
                if x0 < x < x1 and y0 < y < y1:
                    plt.close(fig); return False

    # parallel marks: two chevrons on each line, at the end farther from the labels
    def clearance(xend):
        return min(math.hypot(lx - xend, ly - y) for lx, ly in labels for y in (GAP / 2, -GAP / 2))
    right = clearance(L1) >= clearance(L0)
    sgnx = 1 if right else -1
    xend = L1 if right else L0
    for y in (GAP / 2, -GAP / 2):
        for dx in (0, 16):
            tip = (xend - sgnx * (34 - dx) * px, y)
            for sgn in (1, -1):
                A, B = rot(tip), rot((tip[0] - sgnx * 17 * px, y + sgn * 12 * px))
                ax.plot([A[0], B[0]], [A[1], B[1]], color=INK, lw=2.6, solid_capstyle="round")

    # the two marked angles: an arc, and the label just outside it. For narrow
    # angles the arc grows out toward the label so it is clear which angle it is.
    for ((v, k), text, col), (lx, ly), (r_px, along) in zip(marked, labels, radii):
        a0, a1 = q["regions"][k]
        V = rot(q["P"][v])
        if arcs:
            arc_r = max(ARC_PX, r_px - along - 8) * px
            ax.add_patch(Arc(V, 2 * arc_r, 2 * arc_r, theta1=a0 + q["phi"], theta2=a1 + q["phi"], color=col, lw=2.4))
        L = rot((lx, ly))
        ax.text(L[0], L[1], text, color=col, fontsize=size, fontweight="bold", ha="center", va="center",
                family="DejaVu Sans")

    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="number of questions")
    ap.add_argument("--out", default="transversal_angles", help="output folder")
    ap.add_argument("--seed", type=int, default=None, help="random seed (same seed = same set)")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    sols = []
    for i in range(a.n):
        while True:   # draw; if the picture is too crowded, pick a new question
            q = make_question(rng)
            if draw(q, os.path.join(a.out, "q{:03d}.png".format(i + 1))):
                break
        sols.append(str(q["ans"]))
    with open(os.path.join(a.out, "sols.txt"), "w") as f:
        f.write("\n".join(sols) + "\n")
    print("wrote", a.n, "questions to", a.out)


if __name__ == "__main__":
    main()
