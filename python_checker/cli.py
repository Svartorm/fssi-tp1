from __future__ import annotations

import argparse
import time

from counterexample import bfs_path_to_target, path_avoiding_set
from formula import Kind
from model_checker import EvalStats, label
from model_loader import load_model
from parser import parse_formula


def pretty_labels(model, state: str) -> str:
    labs = sorted(model.labels[state])
    return f"{state}[{','.join(labs)}]"


def main() -> None:
    parser = argparse.ArgumentParser(description="CTL model checker (Python)")
    parser.add_argument("model", help="path to .kripke model")
    parser.add_argument("formula", help='CTL formula, ex: "AG !error"')
    args = parser.parse_args()

    model = load_model(args.model)
    ast = parse_formula(args.formula)

    stats = EvalStats()
    t0 = time.perf_counter()
    sat = label(model, ast, stats)
    elapsed_ms = (time.perf_counter() - t0) * 1000

    sat_sorted = [s for s in model.states if s in sat]
    print(f"satisfying states = {{{', '.join(sat_sorted)}}}")
    print(f"initial {model.init}: {'true' if model.init in sat else 'false'}")
    print(f"fixed-point iterations = {stats.fixed_point_iterations}")
    print(f"elapsed_ms = {elapsed_ms:.3f}")

    if model.init not in sat:
        path = None
        if ast.kind == Kind.AG:
            bad = set(model.states) - label(model, ast.left, EvalStats())
            path = bfs_path_to_target(model, bad)
        elif ast.kind == Kind.EF:
            good = label(model, ast.left, EvalStats())
            path = path_avoiding_set(model, set(model.states) - good)
        elif ast.kind == Kind.EG:
            ok = label(model, ast.left, EvalStats())
            path = path_avoiding_set(model, ok)
        elif ast.kind == Kind.EU:
            phi = label(model, ast.left, EvalStats())
            psi = label(model, ast.right, EvalStats())
            path = path_avoiding_set(model, phi - psi)

        if path:
            print("counterexample:")
            print(" -> ".join(pretty_labels(model, s) for s in path))


if __name__ == "__main__":
    main()
