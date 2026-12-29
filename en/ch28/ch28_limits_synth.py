"""Ch. 28: limit status, shock losses, and limits solved backwards."""
AMT = 1000   # unit: KRW 100 million, example input
LOSS = {"Issuer": 0.60, "Group": 0.60, "BBB-and-below": 0.06}

def judge(use, limit, warn=0.80):
    if use > limit:
        return "Breach"
    return "Warning" if use >= warn * limit else "OK"

def judge_dur(d, lo, hi):
    if d < lo or d > hi:
        return "Breach"
    band = (hi - lo) * 0.1
    return "Warning" if d - lo < band or hi - d < band else "OK"

def shocks(iss, grp, bbb, dur):
    out = {k: v / 100 * LOSS[k] * AMT
           for k, v in zip(LOSS, (iss, grp, bbb))}
    return {**out, "Rates +100bp": dur * 0.01 * AMT}

print(f"Duration 5.5y (3-7) {judge_dur(5.5, 3, 7)}")
for name, use, lim in (("Issuer", 8.5, 10), ("Group", 12, 15),
                       ("BBB-and-below", 10.5, 10)):
    print(f"{name} {use}/{lim}%  used {use / lim:.0%}"
          f"  {judge(use, lim)}")

now, full = shocks(8.5, 12, 10.5, 5.5), shocks(10, 15, 10, 7)
print("\nShock loss (unit: KRW 100 million), now vs all at limit")
print(f"{'':<14} {'Now':>7} {'Limit':>7}")
for k in now:
    print(f"{k:<14} {now[k]:7.1f} {full[k]:7.1f}")
s = sum(now.values())
print(f"Simple sum {s:.1f} ({s / AMT:.1%}), "
      f"all at limit {sum(full.values()):.1f}")
print("If the issuer is inside the largest group: "
      f"{s - now['Issuer']:.1f}")

print("\nLimits implied by tolerable loss")
print(f"{'Loss':>5}{'Iss/Grp':>12}{'<=BBB':>10}{'Dur.':>8}")
for tol in (0.03, 0.05, 0.10):
    print(f"{tol:>5.0%}      {tol / 0.6:6.1%}"
          f"    {min(1, tol / 0.06):6.1%}"
          f"  {tol / 0.01:5.0f}y")
