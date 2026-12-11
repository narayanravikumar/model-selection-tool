"""Command line: python -m model_selection.cli data/options.sample.yaml"""

from __future__ import annotations

import argparse
import json

from .engine import recommend
from .schemas import load_problem


def main() -> None:
    p = argparse.ArgumentParser(description="Rank options with TOPSIS and AHP")
    p.add_argument("problem", help="YAML file with criteria, options and weights or pairwise judgements")
    p.add_argument("--json", action="store_true", help="print raw JSON")
    args = p.parse_args()

    out = recommend(load_problem(args.problem))
    if args.json:
        print(json.dumps(out, indent=2))
        return

    print(f"\n{out['title']}\n")
    print("Weights: " + ", ".join(f"{k} {v:.2f}" for k, v in out["weights"].items()))
    if out["ahp"]:
        a = out["ahp"]
        flag = "consistent" if a["is_consistent"] else "INCONSISTENT, revisit judgements"
        print(f"AHP consistency ratio {a['consistency_ratio']:.3f} ({flag})")
    print()
    for r in out["ranking"]:
        print(f"{r['rank']}. {r['name']:<32} score {r['score']:.3f}  wins {r['win_probability']:.0%} of perturbed runs")
    print(f"\nVerdict: {out['verdict']}")
    for f in out["flip_points"]:
        print(
            f"  If {f['criterion']} weight moves from {f['current_weight']:.2f} "
            f"to {f['flips_at_weight']:.2f}, {f['new_winner']} wins"
        )


if __name__ == "__main__":
    main()
