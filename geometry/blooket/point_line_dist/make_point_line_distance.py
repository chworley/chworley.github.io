"""
Blooket set: distance from a point to a line, read off a grid.
Multiple choice by default; --typed makes a typed-answer set instead.

Each picture is a grid (no axes) with a darker line every 5 squares, one line
through lattice points (mostly slanted, a few horizontal or vertical), and a
point P. The closest point on the line to P (the foot of the perpendicular) is
always a lattice point, so the
exact distance is t*sqrt(a^2 + b^2) for a line with slope b/a. Students read
the slope from the grid, step from P along the opposite-reciprocal direction
until they hit the line, and use the distance formula.

The four choices are exact values like 3√5 or √26, least to greatest. The
wrong ones come from real mistakes:
  * the distance to a nearby point on the line that isn't the closest one
  * counting straight down/across to the line instead of perpendicular
  * miscounting the steps along the perpendicular, or forgetting to square t
  * leaving the answer squared (forgetting the square root)

Writes q001.png, q002.png, ..., sols.txt, and questions.txt.
  multiple choice: sols.txt lines like "√26,3√5,√50,√65,2"
  --typed:         sols.txt lines like "3*sqrt(5)" (always simplified, explicit *,
                   "sqrt(13)" when there's no whole-number factor), and each
                   question says "Type it like 2*sqrt(7)."

Usage:
    python make_point_line_distance.py                  # 200 questions into ./point_line_distance
    python make_point_line_distance.py --n 300 --out dist2 --seed 7
    python make_point_line_distance.py --typed         # 200 typed into ./point_line_distance_typed

Needs numpy and matplotlib.  The multiple-choice choices contain "√", so upload
those with the updated blooket_upload.py (it pastes text through the clipboard;
needs pyperclip). The typed set is plain text: MODE = "typed", no pyperclip.
"""
import argparse
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

QUESTION = "What is the distance from point P to the line?"
# the example uses sqrt(7), which never comes up (every answer is a whole number
# or a whole number times sqrt(2), sqrt(5), sqrt(10), sqrt(13), sqrt(17),
# sqrt(26), sqrt(29), sqrt(34), or sqrt(41)), so it can't give anything away
QUESTION_TYPED = QUESTION + " Type it like 2*sqrt(7)."

# grid sizes (columns, rows): multiples of 5 so the darker lines frame the grid
SIZES = [(20, 15), (20, 15), (20, 15), (15, 10), (15, 15), (20, 20)]
# line directions (run, rise) before a random sign on the rise. Each step along
# the perpendicular has length sqrt(run^2 + rise^2), so answers are multiples of:
DIRS = [(1, 1),                                   # slope 1:          sqrt(2)
        (1, 2), (2, 1),                           # 2, 1/2:           sqrt(5)
        (1, 3), (3, 1),                           # 3, 1/3:           sqrt(10)
        (2, 3), (3, 2),                           # 3/2, 2/3:         sqrt(13)
        (1, 4), (4, 1),                           # 4, 1/4:           sqrt(17)
        (3, 4), (4, 3),                           # 4/3, 3/4:         5 (whole numbers!)
        (5, 1), (1, 5),                           # 1/5, 5:           sqrt(26)
        (5, 2), (2, 5),                           # 2/5, 5/2:         sqrt(29)
        (5, 3), (3, 5),                           # 3/5, 5/3:         sqrt(34)
        (5, 4), (4, 5),                           # 4/5, 5/4:         sqrt(41)
        (1, 0), (0, 1)]                           # horizontal, vertical: 1
# every slanted direction equally likely; horizontal + vertical together about 7%
DIR_WEIGHTS = [1] * (len(DIRS) - 2) + [0.7, 0.7]

GRID = "#cfcfcf"
GRID5 = "#7a7a7a"
LINE = "#1f4e99"
INK = "#111111"


# ---------------------------------------------------------------- arithmetic
def radical(n):
    """sqrt(n) for a whole number n, simplified: 45 -> '3√5', 49 -> '7', 13 -> '√13'."""
    k, m = 1, n
    f = 2
    while f * f <= m:
        while m % (f * f) == 0:
            m //= f * f
            k *= f
        f += 1
    if m == 1:
        return str(k)
    return ("" if k == 1 else str(k)) + "√" + str(m)


def typed(n):
    """sqrt(n) simplified, typed out: 45 -> '3*sqrt(5)', 13 -> 'sqrt(13)', 49 -> '7'."""
    r = radical(n)
    if "√" not in r:
        return r
    k, m = r.split("√")
    return (k + "*" if k else "") + "sqrt(" + m + ")"


# ------------------------------------------------------------------ question
def make_question(rng):
    # pick the slope first and keep it, so slopes that are hard to fit on the grid
    # (like 4/5) come up as often as the others
    a, b = rng.choices(DIRS, weights=DIR_WEIGHTS)[0]
    b *= rng.choice([1, -1])                        # direction along the line: (a, b)
    s = a * a + b * b
    while True:
        W, H = rng.choice(SIZES)
        if s == 1:                                  # horizontal or vertical: count squares
            t = rng.randint(2, 9)
        elif s == 2:
            t = rng.choice([1, 2, 2, 3, 3, 4, 5])
        else:                                       # bigger steps: P must still fit on the grid
            t = rng.choice([1, 2, 2, 3])
        side = rng.choice([1, -1])
        nx, ny = -b * side, a * side                # perpendicular step from the line toward P
        F = (rng.randint(1, W - 1), rng.randint(1, H - 1))
        P = (F[0] + t * nx, F[1] + t * ny)
        if not (1 <= P[0] <= W - 1 and 1 <= P[1] <= H - 1):
            continue
        # lattice points of the line inside the grid: enough to read the slope
        on = [(F[0] + j * a, F[1] + j * b) for j in range(-40, 41)]
        on = [p for p in on if 0 <= p[0] <= W and 0 <= p[1] <= H]
        if len(on) >= 3:
            break

    correct = t * t * s                             # every choice is stored as its square
    pool = []

    def add(sq):
        if sq != correct and sq > 0 and sq not in pool:
            pool.append(sq)

    add(s * (t * t + 1))                            # neighbor point on the line
    add(s * (t * t + 4))                            # two points over
    add((t + 1) ** 2 * s)                           # one step too many
    if t > 1:
        add((t - 1) ** 2 * s)                       # one step too few
        add(t * s)                                  # forgot to square t
    if a != 0 and b != 0 and (t * s) % abs(a) == 0:
        add((t * s // abs(a)) ** 2)                 # counted straight up/down to the line
    if a != 0 and b != 0 and (t * s) % abs(b) == 0:
        add((t * s // abs(b)) ** 2)                 # counted straight across to the line
    add((t * (abs(a) + abs(b))) ** 2)               # walked the grid (over + up)
    add((t * t * s) ** 2)                           # forgot the square root
    add(t * t * (abs(a) + abs(b)))                  # forgot to square the run and rise
    add(t * t)                                      # counted steps, not their length

    # Choose where the right answer lands first, so it isn't usually the smallest.
    lower = [q for q in pool if q < correct]
    higher = [q for q in pool if q > correct]
    k = rng.choice([k for k in range(4) if len(lower) >= k and len(higher) >= 3 - k])

    def take(group, m):
        # prefer radical-looking wrong answers, so the right one doesn't stand out
        group = sorted(group, key=lambda q: rng.random() * (1 if math.isqrt(q) ** 2 != q else 3))
        return group[:m]

    squares = sorted(take(lower, k) + take(higher, 3 - k) + [correct])
    return {
        "W": W, "H": H, "a": a, "b": b, "F": F, "P": P, "n": (nx, ny),
        "question": QUESTION,
        "choices": [radical(q) for q in squares],
        "correct": squares.index(correct) + 1,
        "answer": radical(correct),
        "typed": typed(correct),
    }


# --------------------------------------------------------------------- draw
def draw(q, path):
    W, H, a, b = q["W"], q["H"], q["a"], q["b"]
    fig = plt.figure(figsize=(9, 6.75), dpi=100)
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94])
    ax.set_xlim(-0.6, W + 0.6)
    ax.set_ylim(-0.6, H + 0.6)
    ax.set_aspect("equal")
    ax.axis("off")

    for i in range(W + 1):
        bold = i % 5 == 0
        ax.plot([i, i], [0, H], color=GRID5 if bold else GRID, lw=1.6 if bold else 0.8, zorder=1)
    for j in range(H + 1):
        bold = j % 5 == 0
        ax.plot([0, W], [j, j], color=GRID5 if bold else GRID, lw=1.6 if bold else 0.8, zorder=1)

    # the line, clipped to the grid, with arrowheads at the edges
    F = q["F"]
    ts = []
    for lo, hi, f0, d in ((0, W, F[0], a), (0, H, F[1], b)):
        if d == 0:                                  # horizontal/vertical: no limit this way
            continue
        t1, t2 = (lo - f0) / d, (hi - f0) / d
        ts.append((min(t1, t2), max(t1, t2)))
    t0, t1 = max(lo for lo, hi in ts), min(hi for lo, hi in ts)
    p0 = (F[0] + t0 * a, F[1] + t0 * b)
    p1 = (F[0] + t1 * a, F[1] + t1 * b)
    ax.annotate("", xy=p1, xytext=p0, zorder=3,
                arrowprops=dict(arrowstyle="<|-|>", color=LINE, lw=2.6, mutation_scale=22,
                                shrinkA=0, shrinkB=0))

    # P, labeled on the side away from the line
    P, (nx, ny) = q["P"], q["n"]
    ax.plot(*P, "o", color=INK, ms=11, zorder=7)
    L = math.hypot(nx, ny)
    ux, uy = nx / L, ny / L
    cell = min(0.94 * 900 / (W + 1.2), 0.94 * 675 / (H + 1.2))   # pixels per grid square
    r = 42 / cell                                   # label center sits 42 pixels from the dot
    lx, ly = P[0] + r * ux, P[1] + r * uy
    if not (0.3 <= lx <= W - 0.3 and 0.3 <= ly <= H - 0.3):     # no room outside: go sideways
        lx, ly = P[0] - r * uy, P[1] + r * ux
        if not (0.3 <= lx <= W - 0.3 and 0.3 <= ly <= H - 0.3):
            lx, ly = P[0] + r * uy, P[1] - r * ux
    ax.text(lx, ly, "P", fontsize=24, fontweight="bold", color=INK, ha="center", va="center",
            zorder=6, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))

    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="number of questions")
    ap.add_argument("--out", default=None, help="output folder")
    ap.add_argument("--typed", action="store_true", help="typed answers like 3*sqrt(5) instead of multiple choice")
    ap.add_argument("--seed", type=int, default=None, help="random seed (same seed = same set)")
    args = ap.parse_args()
    if args.out is None:
        args.out = "point_line_distance_typed" if args.typed else "point_line_distance"
    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)
    sols, questions = [], []
    for i in range(args.n):
        q = make_question(rng)
        draw(q, os.path.join(args.out, "q{:03d}.png".format(i + 1)))
        if args.typed:
            sols.append(q["typed"])
            questions.append(QUESTION_TYPED)
        else:
            sols.append(",".join(q["choices"]) + "," + str(q["correct"]))
            questions.append(q["question"])
    with open(os.path.join(args.out, "sols.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(sols) + "\n")
    with open(os.path.join(args.out, "questions.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(questions) + "\n")
    print("wrote", args.n, "questions to", args.out)


if __name__ == "__main__":
    main()
