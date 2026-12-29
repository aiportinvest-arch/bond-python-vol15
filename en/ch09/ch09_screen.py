# Run screen A10 and check it against the ch09_tree_synth.py tree
from math import exp
from ch09_host import load, screen
from ch09_tree_synth import cb_tree

# data key: filing type "decision to issue convertible bonds"
CB_KEY = "\uC804\uD658\uC0AC\uCC44\uAD8C\uBC1C\uD589\uACB0\uC815"
NAMES = {CB_KEY: "CB issuance decision"}

print("Setting: screen value, bond, option | Python value")
for name, o, k in [
        ("Start values", {}, {}),
        ("60 steps", {"n": 60}, {"n": 60}),
        ("Hazard rate 5%", {"lam": 5}, {"lam": 0.05}),
        ("Put 105", {"put": 105}, {"put": 105}),
        ("Refixing 70%, stock 35", {"refix": 70, "S0": 35},
         {"refix": 0.7, "S0": 35}),
        ("3y, coupon 2%", {"T": 3, "c": 2}, {"T": 3})]:
    s = screen("A10", **o)[0]
    cpn = sum(2 * exp(-0.06 * t) for t in (1, 2, 3)) if "c" in o else 0
    py = cb_tree(**k)[0] + cpn     # coupon PV is added outside the tree
    print(f"{name}: {s['cb']}, {s['bf']}, {s['ov']} | {py:.3f}")

x = [r[1] for r in load("fi_etf_stats")["CWB"]]
y = [x[i] / x[i - 250] - 1 for i in range(250, len(x))]
q = [x[i] / x[i - 60] - 1 for i in range(60, len(x))]
print(f"CWB {len(x)} trading days:",
      f"250-day {min(y):+.1%} to {max(y):+.1%},",
      f"60-day low {min(q):+.1%}")
counts = load("fi_mezz")["counts_page1"]
print("Filing counts", {NAMES.get(k, k): n for k, n in counts.items()})
print("CB issues", load("fi_market_map")["mezz"]["CB"])
