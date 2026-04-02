from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class KripkeModel:
    aps: list[str] = field(default_factory=list)
    states: list[str] = field(default_factory=list)
    labels: dict[str, set[str]] = field(default_factory=dict)
    succ: dict[str, list[str]] = field(default_factory=dict)
    init: str | None = None

    def add_ap(self, ap: str) -> None:
        if ap not in self.aps:
            self.aps.append(ap)

    def add_state(self, name: str, initial: bool = False, labels: set[str] | None = None) -> None:
        if name in self.states:
            raise ValueError(f"state already exists: {name}")
        self.states.append(name)
        self.labels[name] = set(labels or set())
        self.succ[name] = []
        if initial:
            if self.init is not None:
                raise ValueError("multiple initial states are not allowed")
            self.init = name

    def add_transition(self, src: str, dst: str) -> None:
        if src not in self.succ or dst not in self.succ:
            raise ValueError(f"unknown state in transition: {src} -> {dst}")
        self.succ[src].append(dst)

    def check_well_formed(self) -> None:
        if self.init is None:
            raise ValueError("missing initial state")
        for state in self.states:
            for ap in self.labels.get(state, set()):
                if ap not in self.aps:
                    raise ValueError(f"unknown AP '{ap}' used in state '{state}'")
