from __future__ import annotations

from pathlib import Path
from time import perf_counter
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from model_checker import EvalStats, label
from model_loader import load_model
from parser import parse_formula


TEST_PLAN = {
    "models/part1_mutex.kripke": [
        "AG !error",
        "EF critical",
        "EF error",
        "E[p U critical]",
        "A[p U critical]",
        "EG p",
        "AX q",
    ],
    "models/liveness_cycle.kripke": [
        "EF done",
        "AG EF done",
        "EG a",
        "AF done",
        "E[a U done]",
        "A[a U done]",
        "EX b",
    ],
    "models/safety_deadlock.kripke": [
        "AG !error",
        "EF error",
        "AF error",
        "EG ready",
        "AX busy",
        "E[ready U error]",
        "A[ready U error]",
    ],
}


def main() -> None:
    root = ROOT

    for model_rel, formulas in TEST_PLAN.items():
        model_path = root / model_rel
        model = load_model(model_path)
        print(f"\n=== {model_rel} ===")

        for formula in formulas:
            ast = parse_formula(formula)
            stats = EvalStats()
            t0 = perf_counter()
            sat = label(model, ast, stats)
            dt_ms = (perf_counter() - t0) * 1000
            verdict = "true" if model.init in sat else "false"
            print(
                f"{formula:24s} | init={verdict:5s} | sat={len(sat):2d} | it={stats.fixed_point_iterations:2d} | ms={dt_ms:7.3f}"
            )


if __name__ == "__main__":
    main()
