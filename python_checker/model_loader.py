from __future__ import annotations

from pathlib import Path

from kripke import KripkeModel


def load_model(path: str | Path) -> KripkeModel:
    model = KripkeModel()
    p = Path(path)

    for lineno, raw_line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        parts = line.split()
        head = parts[0]

        if head == "AP":
            for ap in parts[1:]:
                model.add_ap(ap)
            continue

        if head == "state":
            if len(parts) < 2:
                raise ValueError(f"line {lineno}: malformed state declaration")
            name = parts[1]
            initial = False
            labels: set[str] = set()
            for token in parts[2:]:
                if token == "init":
                    initial = True
                else:
                    labels.add(token)
            model.add_state(name, initial=initial, labels=labels)
            continue

        if head == "trans":
            if len(parts) != 3:
                raise ValueError(f"line {lineno}: malformed transition declaration")
            model.add_transition(parts[1], parts[2])
            continue

        raise ValueError(f"line {lineno}: unknown directive '{head}'")

    model.check_well_formed()
    return model
