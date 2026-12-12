"""Check every change of depth in the sealed live evidence."""
TARGETS = {"pursuit": 7, "switchback": 5, "swarm": 4, "detour": 3, "escape": 0}


def validate_metrics(final, instance):
    m = final["metrics"]
    target = TARGETS[instance["family"]]
    steps = final["steps"]
    if (m["family"] != instance["family"] or type(m["tick"]) is not int
            or m["tick"] != steps or not isinstance(m["changes"], list)):
        raise ValueError("Wrong scenario or turn count")

    previous, depth = 0, 9
    for step, event, after in m["changes"]:
        if (type(step) is not int or not previous < step <= steps
                or type(after) is not int or depth == target):
            raise ValueError("Invalid order of depth changes")
        if event == "exit":
            # Every board starts eight columns away from its exit.
            if step - previous < 8 or after != depth - 1:
                raise ValueError("Unreachable or skipped exit")
        elif event == "caught":
            if depth == 9 or after != depth + 1:
                raise ValueError("Invalid throwback")
        else:
            raise ValueError("Unknown change of depth")
        previous, depth = step, after

    win = depth == target
    if (type(m["depth"]) is not int or m["depth"] != depth or m["escaped"] is not (depth == 0)
            or type(m["win"]) is not int or m["win"] != int(win) or final["success"] != win
            or final["return"] != int(win) or final["terminated"] != win or final["truncated"]
            or (win and previous != steps)):
        raise ValueError("Outcome disagrees with depth changes")
