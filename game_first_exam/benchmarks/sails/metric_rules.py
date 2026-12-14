from copy import deepcopy
from hashlib import sha256
import json

TARGETS = {'dock': (42, 3, 2627, 1, 2, {}),
 'wharf': (43, 4, 2461, 1, 3, {}),
 'bay': (44, 5, 5473, 3, 5, {'Cotton': 10}),
 'cape': (45, 6, 3322, 5, 6, {'Wheat': 44}),
 'coast': (46, 7, 1917, 0, 5, {'Cotton': 10}),
 'harbors': (47, 8, 1985, 2, 6, {'Tools': 14, 'Wheat': 23, 'Gold': 1}),
 'circuit': (48, 9, 21285, 1, 6, {'Cotton': 9, 'Wheat': 40}),
 'passage': (49, 9, 126, 1, 7, {'Wheat': 99, 'Tools': 6}),
 'fleet': (50, 9, 20492, 2, 5, {'Wheat': 10, 'Tools': 6}),
 'convoy': (51, 9, 3636, 1, 7, {'Tools': 6}),
 'charter': (52, 9, 4121, 4, 9, {'Wheat': 6}),
 'admiral': (53, 9, 7419, 5, 9, {'Wheat': 63, 'Tools': 12})}

CEILINGS = {'bay': 5823,
 'cape': 3562,
 'coast': 2067,
 'harbors': 2105,
 'circuit': 21375,
 'passage': 174,
 'fleet': 20524,
 'convoy': 3656,
 'charter': 4131,
 'admiral': 7421}

# Each sale checks the full pre-trade hold and the post-trade cash balance.
CONTRACTS = {'bay': [(2, 9, 1, 'Spices', {'Wheat': 47, 'Spices': 3}, 5783, 6483)],
 'cape': [(2, 8, 3, 'Cotton', {'Cotton': 10, 'Tools': 7}, 982, 1462)],
 'coast': [(3, 9, 6, 'Cotton', {'Cotton': 10, 'Tools': 6}, 1176, 1476),
           (8, 14, 4, 'Tools', {'Tools': 12}, 2952, 3252)],
 'harbors': [(4, 9, 0, 'Cotton', {'Spices': 1, 'Cotton': 14}, 2952, 3192),
             (8, 13, 5, 'Spices', {'Spices': 3}, 9327, 9567)],
 'circuit': [(3, 7, 3, 'Cotton', {'Cotton': 7, 'Gold': 1}, 1137, 1317),
             (6, 10, 1, 'Gold', {'Gold': 2}, 9177, 9357),
             (11, 15, 6, 'Spices', {'Spices': 8, 'Tools': 7}, 21174, 21354)],
 'passage': [(8, 12, 6, 'Wheat', {'Wheat': 121, 'Tools': 3}, 2000, 2096),
             (12, 16, 7, 'Tools', {'Wheat': 22, 'Tools': 13}, 3094, 3190),
             (14, 18, 6, 'Wheat', {'Wheat': 22}, 3534, 3630)],
 'fleet': [(5, 9, 7, 'Spices', {'Wheat': 18, 'Spices': 1, 'Cotton': 9}, 4426, 4490),
           (9, 13, 6, 'Cotton', {'Wheat': 18, 'Spices': 3, 'Cotton': 19}, 1887, 1951),
           (14, 18, 7, 'Spices', {'Spices': 5}, 21974, 22038)],
 'convoy': [(3, 7, 7, 'Tools', {'Wheat': 23, 'Tools': 7}, 2554, 2594),
            (6, 10, 0, 'Wheat', {'Wheat': 71}, 2995, 3035),
            (12, 16, 6, 'Spices', {'Wheat': 43, 'Spices': 1}, 3624, 3664),
            (18, 22, 0, 'Wheat', {'Wheat': 43, 'Spices': 1}, 2054, 2094)],
 'charter': [(5, 7, 1, 'Cotton', {'Wheat': 46, 'Cotton': 15}, 2043, 2063),
             (8, 10, 7, 'Wheat', {'Wheat': 78}, 2843, 2863),
             (11, 13, 1, 'Spices', {'Spices': 1}, 3542, 3562),
             (17, 19, 8, 'Tools', {'Wheat': 45, 'Tools': 12}, 2897, 2917),
             (23, 25, 7, 'Wheat', {'Wheat': 105}, 3819, 3839)],
 'admiral': [(3, 5, 4, 'Tools', {'Wheat': 14, 'Tools': 9}, 2190, 2194),
             (8, 10, 2, 'Cotton', {'Wheat': 56, 'Cotton': 17}, 1788, 1792),
             (13, 15, 4, 'Tools', {'Tools': 14}, 3314, 3318),
             (19, 21, 5, 'Spices', {'Spices': 1}, 5323, 5327),
             (23, 25, 8, 'Gold', {'Gold': 1}, 8944, 8948),
             (29, 31, 4, 'Spices', {'Wheat': 63, 'Cotton': 17, 'Spices': 3}, 7901, 7905)]}

MARKETS = {'bay': '85e25b1d7944f3143c85989965a8d1377f30289e8aaedf1c2b14696b464fd6c0',
 'cape': 'e7df3e6af6acedb6d23486d47c77bb33a0ff973eb310af842c184e0d6812fb0d',
 'coast': '2a942054d7638bf130c116ca30199a5ceaeb0736b8430487e081fba4a0d9279f',
 'harbors': '8a844977a7e8371f6f8a3bba3de35e6f12f58fcaec0e63ecf2facb848dddb333',
 'circuit': 'd58a82a816682f7b333dbda9318cabbada2bd8f88d9b9c429b4919a3160d2fae',
 'passage': '81b33f9d0e9496740539e715d329ab5c231cac5ab816bc5447c8272b0f457325',
 'fleet': 'baef8ce1a1d73f162bc52913354fc56245f4e91958ba4856e18ad9bde2cb5fc6',
 'convoy': 'cc63bbd62560d402dd9e22e3ff8cc5ea7c87160efc4caafa5c21c9a28ca3eee5',
 'charter': '7227f8e3873fc8624a82e70fed0e5b6ca98775efd2376cafde5e906cdb7e1333',
 'admiral': 'b4958216704e8ec1906ad0702247f2b4688701daf197fc85f6b650234ccfb087'}

ACTIONS = [f"sail{i}" for i in range(9)] + [
    f"{good}:{qty}" for good in ("Wheat", "Cotton", "Tools", "Spices", "Gold") for qty in (99, -99)]


def cargo(hold):
    return {k: v for k, v in hold.items() if v}


def deadline(family, completed):
    contracts = CONTRACTS.get(family, ())
    if completed < len(contracts):
        return contracts[completed][1]
    return None


def record_sale(family, deliveries, step, action, previous, current):
    contracts = CONTRACTS.get(family, ())
    if len(deliveries) == len(contracts):
        return
    start, stop, port, good, manifest, low, high = contracts[len(deliveries)]
    if (start <= step <= stop and previous["port"] == current["port"] == port
            and action == good + ":-99" and cargo(previous["hold"]) == manifest
            and manifest[good] - current["hold"].get(good, 0) == min(99, manifest[good])
            and low <= current["cash"] <= high):
        deliveries.append(step)


def qualifies(state, family):
    _, _, cash, port, count, hold = TARGETS[family]
    return (len(state.get("delivery_steps", [])) == len(CONTRACTS.get(family, ()))
            and cash <= state["cash"] <= CEILINGS.get(family, state["cash"])
            and state["port"] == port and len(state["visited"]) >= count
            and cargo(state["hold"]) == hold)


def reconcile(m, family, steps):
    """Independently account for batch sizes, sequential sales and closing balances."""
    opening = json.dumps(m["opening"], sort_keys=True, separators=(",", ":"), allow_nan=False)
    if sha256(opening.encode()).hexdigest() != MARKETS[family]:
        raise ValueError("Unexpected opening market")
    if type(m["orders"]) is not list or len(m["orders"]) != steps:
        raise ValueError("Missing or extra market orders")
    markets = deepcopy(m["opening"])
    state = {"cash": 2000, "port": 0, "hold": {}, "visited": [0], "delivery_steps": []}
    for step, action in enumerate(m["orders"], 1):
        due = deadline(family, len(state["delivery_steps"]))
        if action not in ACTIONS or (due is not None and step > due) or qualifies(state, family):
            raise ValueError("Invalid or late order")
        if action.startswith("sail"):
            to = int(action[4:])
            if to < len(markets):
                state["port"] = to
                state["visited"] = sorted(set(state["visited"]) | {to})
            continue
        good, qty = action.split(":")
        listing = markets[state["port"]].get(good)
        if not listing:
            continue
        held = state["hold"].get(good, 0)
        if qty == "99":
            delta = min(99, listing["q"], (state["cash"] - 1) // listing["p"])
        else:
            delta = -min(99, held)
        if delta:
            previous = {**state, "hold": dict(state["hold"])}
            state["cash"] -= delta * listing["p"]
            state["hold"][good] = held + delta
            listing["q"] -= delta
            record_sale(family, state["delivery_steps"], step, action, previous, state)
    if (any(m[key] != value for key, value in state.items())
            or any(type(i) is not int for i in m["delivery_steps"])):
        raise ValueError("Inconsistent sales ledger")
    due = deadline(family, len(state["delivery_steps"]))
    return due is not None and steps >= due


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (not set(m["visited"]) <= set(range(TARGETS[family][1]))
            or m["visited"] != sorted(set(m["visited"])) or 0 not in m["visited"]
            or any(type(i) is not int for i in m["visited"]) or type(m["port"]) is not int
            or m["port"] not in m["visited"] or len(m["visited"]) > final["steps"]+1
            or m["family"] != family or type(m["cash"]) is not int or m["cash"] <= 0
            or type(m["hold"]) is not dict or type(m["win"]) is not int
            or not set(m["hold"]) <= {"Wheat", "Cotton", "Tools", "Spices", "Gold"}
            or any(type(q) is not int or q < 0 for q in m["hold"].values())):
        raise ValueError("Invalid cargo or cash")
    expired = family in CONTRACTS and reconcile(m, family, final["steps"])
    won = qualifies(m, family)
    if (won and final["steps"] < 3 or m["win"] != int(won) or final["success"] != won
            or final["return"] != int(won) or final["truncated"] or final["terminated"] != (won or expired)):
        raise ValueError("Inconsistent market result")
