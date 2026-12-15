"""Independent integer checks against the frozen layouts, with no simulator imports."""
from instance_schema import load_layout


def cascade(neighbours, seeds, case):
    active = set(case["active"]) | seeds
    p, q = case["fraction"]
    for _ in range(case["deadline"]):
        wave = {i for i, adj in enumerate(neighbours)
                if i not in active and adj and len(adj & active) * q >= p * len(adj)}
        if not wave:
            break
        active.update(wave)
    passed = set(case["required"]) <= active and active.isdisjoint(case["protected"])
    return {"active": sorted(active), "passed": passed}


def outcomes(layout, choices):
    edits = [layout["options"][i] for i in choices]
    if layout["mode"] == "panel":
        selected = set(edits)
        results = []
        for motions in layout["meetings"]:
            votes = [sum(((abs(lit) - 1) in selected) == (lit > 0) for lit in panel)
                     for panel in motions]
            results.append({"votes": votes, "passed": all(k in (2, 3) for k in votes)})
        return results

    seeds = set()
    edges = set(map(tuple, layout["edges"]))
    if layout["mode"] == "cut":
        edges.difference_update(map(tuple, edits))
    elif layout["mode"] == "seed":
        seeds = set(edits)
    else:
        edges.update(map(tuple, edits))
    neighbours = [set() for _ in range(layout["people"])]
    for i, j in edges:
        neighbours[i].add(j)
        neighbours[j].add(i)
    return [cascade(neighbours, seeds, case) for case in layout["cases"]]


def validate_metrics(final, instance):
    m = final["metrics"]
    if m["tick"] != final["steps"] or m["family"] != instance["family"]:
        raise ValueError("Episode identity or timing mismatch")
    layout = load_layout(instance["family"])
    choices = m["chosen"]
    if (not isinstance(choices, list) or len(choices) > layout["budget"]
            or any(type(i) is not int or not 0 <= i < len(layout["options"]) for i in choices)
            or choices != sorted(set(choices))):
        raise ValueError("Invalid selection")
    submitted = m["submitted"]
    if type(submitted) is not bool or len(choices) + int(submitted) > final["steps"]:
        raise ValueError("Invalid submission")
    results = outcomes(layout, choices) if submitted else []
    if results != m["results"]:
        raise ValueError("Native outcomes disagree with submitted plan")
    score = sum(r["passed"] for r in results) / len(results) if results else 0
    won = score == 1
    expected = "WIN" if won else "LOSS" if submitted else "PLAY"
    if (m["status"] != expected or final["terminated"] != submitted or final["truncated"]
            or m["win"] != int(won) or final["success"] != won
            or m["coverage"] != score or final["return"] != score):
        raise ValueError("Coverage or completion mismatch")
