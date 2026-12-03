"""
Blooket set (multiple choice): two parallel lines cut by a transversal, at a
random orientation, with the eight angles numbered 1-8. Each question asks,
e.g., "Angle 3 and which angle are alternate interior angles?" The four
choices are angle numbers, least to greatest.

Numbering, as in most textbooks: at the first intersection 1 and 2 are on one
side of the line and 3 and 4 on the other; 5-8 are in the same positions at the
second intersection (so 1 and 5 are corresponding, and so on).

Writes q001.png, q002.png, ..., sols.txt (lines like "2,3,6,7,3": four
choices, then the number of the correct one), and questions.txt (the question
for each picture, one per line; the uploader types these).

Usage:
    python make_transversal_numbered.py                  # 200 questions into ./transversal_numbered
    python make_transversal_numbered.py --n 500 --out p5 --seed 7

Needs make_transversal_angles.py and make_transversal_relationships.py in the
same folder, plus numpy and matplotlib.
"""
import argparse
import os
import random

import make_transversal_angles as base
from make_transversal_relationships import RELATIONSHIPS, SPOTS, relationship

# local regions: 0 above-right, 1 above-left, 2 below-left, 3 below-right
POSITION = {1: 1, 0: 2, 2: 3, 3: 4}


def number(spot):
    line, region = spot
    return POSITION[region] + (0 if line == "top" else 4)


def make_question(rng):
    q = base.make_question(rng)           # orientation and the picture's geometry
    rel = rng.choice(RELATIONSHIPS)
    while True:                           # an angle that has a partner of this kind
        k = rng.choice(SPOTS)
        partners = [s for s in SPOTS if s != k and relationship(k, s) == rel]
        if partners:
            break
    partner = partners[0]
    # wrong choices: first the angles related to k in other named ways, then any others
    related = [s for s in SPOTS if s not in (k, partner) and relationship(k, s)]
    others = [s for s in SPOTS if s not in (k, partner) and s not in related]
    rng.shuffle(related); rng.shuffle(others)
    wrong = (related + others)[:3]
    choices = sorted(number(s) for s in wrong + [partner])
    q["marks"] = [(s, str(number(s)), base.INK) for s in SPOTS]
    q["arcs"] = False
    q["size"] = 22
    q["question"] = f"Angle {number(k)} and which angle are {rel} angles?"
    q["choices"] = choices
    q["correct"] = choices.index(number(partner)) + 1
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="number of questions")
    ap.add_argument("--out", default="transversal_numbered", help="output folder")
    ap.add_argument("--seed", type=int, default=None, help="random seed (same seed = same set)")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(a.out, exist_ok=True)
    sols, questions = [], []
    for i in range(a.n):
        while True:   # draw; if the numbers would be crowded, pick a new picture
            q = make_question(rng)
            if base.draw(q, os.path.join(a.out, "q{:03d}.png".format(i + 1))):
                break
        sols.append(",".join(map(str, q["choices"])) + "," + str(q["correct"]))
        questions.append(q["question"])
    with open(os.path.join(a.out, "sols.txt"), "w") as f:
        f.write("\n".join(sols) + "\n")
    with open(os.path.join(a.out, "questions.txt"), "w") as f:
        f.write("\n".join(questions) + "\n")
    print("wrote", a.n, "questions to", a.out)


if __name__ == "__main__":
    main()
