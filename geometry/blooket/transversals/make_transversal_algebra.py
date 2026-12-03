"""
Blooket set (typed answer): two parallel lines cut by a transversal, at a
random orientation. Two angles are labeled with expressions in x, like
(3x + 10)° and (5x - 20)°, or one expression and one number. Students decide
whether the angles are congruent or supplementary, solve, and type x.
x is always a whole number.

Writes q001.png, q002.png, ... and sols.txt (the value of x, one per line).

Usage:
    python make_transversal_algebra.py                   # 200 questions into ./transversal_algebra
    python make_transversal_algebra.py --n 500 --out p4 --seed 7

Needs make_transversal_angles.py in the same folder, plus numpy and matplotlib.
"""
import argparse
import os
import random

import make_transversal_angles as base

MINUS = "−"   # a real minus sign, which reads better than a hyphen


def expr(a, b):
    """The label for a*x + b degrees, e.g. (3x + 10)°, (x − 25)°, 4x°."""
    ax = "x" if a == 1 else f"{a}x"
    if b == 0:
        return f"{ax}°"
    return f"({ax} {'+' if b > 0 else MINUS} {abs(b)})°"


def make_question(rng):
    q = base.make_question(rng)          # orientation, the two angles, and their true measures
    m1, m2 = q["g"], q["ans"]
    one_number = rng.random() < 0.25      # sometimes one angle is just a number
    while True:
        x = rng.randint(2, 25)
        a, c = rng.randint(1, 6), rng.randint(1, 6)
        b, d = m1 - a * x, m2 - c * x
        if not (-60 <= b <= 120 and -60 <= d <= 120):
            continue
        if not one_number and m1 == m2 and a == c:     # 3x + b = 3x + d says nothing about x
            continue
        if a == 1 and b == 0:                          # a bare "x°" is too easy
            continue
        if not one_number and c == 1 and d == 0:
            continue
        break
    t1 = expr(a, b)
    t2 = f"{m2}°" if one_number else expr(c, d)
    labels = [(q["given"], t1), (q["target"], t2)]
    rng.shuffle(labels)
    q["marks"] = [(labels[0][0], labels[0][1], base.INK), (labels[1][0], labels[1][1], base.QCOLOR)]
    q["ans"] = x
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="number of questions")
    ap.add_argument("--out", default="transversal_algebra", help="output folder")
    ap.add_argument("--seed", type=int, default=None, help="random seed (same seed = same set)")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    sols = []
    for i in range(a.n):
        while True:   # draw; if the picture is too crowded, pick a new question
            q = make_question(rng)
            if base.draw(q, os.path.join(a.out, "q{:03d}.png".format(i + 1))):
                break
        sols.append(str(q["ans"]))
    with open(os.path.join(a.out, "sols.txt"), "w") as f:
        f.write("\n".join(sols) + "\n")
    print("wrote", a.n, "questions to", a.out)


if __name__ == "__main__":
    main()
