from __future__ import annotations

from dataclasses import dataclass

from formula import Formula, Kind
from kripke import KripkeModel


@dataclass
class EvalStats:
    fixed_point_iterations: int = 0


def label(model: KripkeModel, formula: Formula, stats: EvalStats | None = None) -> set[str]:
    if stats is None:
        stats = EvalStats()

    kind = formula.kind

    if kind == Kind.TRUE:
        return set(model.states)
    if kind == Kind.FALSE:
        return set()
    if kind == Kind.ATOM:
        return {s for s in model.states if formula.atom in model.labels[s]}

    if kind == Kind.NOT:
        return set(model.states) - label(model, formula.left, stats)
    if kind == Kind.AND:
        return label(model, formula.left, stats) & label(model, formula.right, stats)
    if kind == Kind.OR:
        return label(model, formula.left, stats) | label(model, formula.right, stats)
    if kind == Kind.IMPLIES:
        left = label(model, formula.left, stats)
        right = label(model, formula.right, stats)
        return (set(model.states) - left) | right

    if kind == Kind.EX:
        sat = label(model, formula.left, stats)
        return {s for s in model.states if any(t in sat for t in model.succ[s])}

    if kind == Kind.AX:
        sat = label(model, formula.left, stats)
        return {s for s in model.states if all(t in sat for t in model.succ[s])}

    if kind == Kind.EF:
        base = label(model, formula.left, stats)
        return _lfp_ef(model, base, stats)

    if kind == Kind.EG:
        base = label(model, formula.left, stats)
        return _gfp_eg(model, base, stats)

    if kind == Kind.EU:
        phi = label(model, formula.left, stats)
        psi = label(model, formula.right, stats)
        return _lfp_eu(model, phi, psi, stats)

    if kind == Kind.AF:
        phi = label(model, formula.left, stats)
        return set(model.states) - _gfp_eg(model, set(model.states) - phi, stats)

    if kind == Kind.AG:
        phi = label(model, formula.left, stats)
        return set(model.states) - _lfp_ef(model, set(model.states) - phi, stats)

    if kind == Kind.AU:
        phi = label(model, formula.left, stats)
        psi = label(model, formula.right, stats)
        return _lfp_au(model, phi, psi, stats)

    raise ValueError(f"unsupported formula kind: {kind}")


def _lfp_ef(model: KripkeModel, base: set[str], stats: EvalStats) -> set[str]:
    z = set(base)
    while True:
        ex_z = {s for s in model.states if any(t in z for t in model.succ[s])}
        nxt = z | ex_z
        if nxt == z:
            return z
        z = nxt
        stats.fixed_point_iterations += 1


def _gfp_eg(model: KripkeModel, base: set[str], stats: EvalStats) -> set[str]:
    z = set(base)
    while True:
        ex_z = {s for s in model.states if any(t in z for t in model.succ[s])}
        nxt = base & ex_z
        if nxt == z:
            return z
        z = nxt
        stats.fixed_point_iterations += 1


def _lfp_eu(model: KripkeModel, phi: set[str], psi: set[str], stats: EvalStats) -> set[str]:
    z = set(psi)
    while True:
        ex_z = {s for s in model.states if any(t in z for t in model.succ[s])}
        nxt = psi | (phi & ex_z)
        if nxt == z:
            return z
        z = nxt
        stats.fixed_point_iterations += 1


def _lfp_au(model: KripkeModel, phi: set[str], psi: set[str], stats: EvalStats) -> set[str]:
    z = set(psi)
    while True:
        ax_z = {s for s in model.states if all(t in z for t in model.succ[s])}
        nxt = psi | (phi & ax_z)
        if nxt == z:
            return z
        z = nxt
        stats.fixed_point_iterations += 1
