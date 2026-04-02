from __future__ import annotations

from collections import deque

from kripke import KripkeModel


def find_initial(model: KripkeModel) -> str:
    if model.init is None:
        raise ValueError("model has no initial state")
    return model.init


def bfs_path_to_target(model: KripkeModel, target: set[str]) -> list[str] | None:
    start = find_initial(model)
    parent: dict[str, str | None] = {start: None}
    queue = deque([start])

    while queue:
        state = queue.popleft()
        if state in target:
            return reconstruct(parent, state)
        for nxt in model.succ[state]:
            if nxt not in parent:
                parent[nxt] = state
                queue.append(nxt)

    return None


def path_avoiding_set(model: KripkeModel, allowed: set[str]) -> list[str] | None:
    start = find_initial(model)
    stack: list[str] = []
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(state: str) -> list[str] | None:
        stack.append(state)
        visiting.add(state)
        visited.add(state)

        if state not in allowed:
            return list(stack)

        for nxt in model.succ[state]:
            if nxt not in allowed:
                return list(stack) + [nxt]
            if nxt not in visited:
                path = dfs(nxt)
                if path is not None:
                    return path
            elif nxt in visiting:
                return list(stack) + [nxt]

        visiting.remove(state)
        stack.pop()
        return None

    return dfs(start)


def reconstruct(parent: dict[str, str | None], end: str) -> list[str]:
    path = [end]
    cur = end
    while parent[cur] is not None:
        cur = parent[cur]  # type: ignore[assignment]
        path.append(cur)
    path.reverse()
    return path
