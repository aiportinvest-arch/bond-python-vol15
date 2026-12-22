"""28장 한도 판정과 충격 손실, 거꾸로 구한 한도."""
AMT = 1000   # 억원, 예시 입력
LOSS = {"발행사": 0.60, "계열": 0.60, "BBB 이하": 0.06}

def judge(use, limit, warn=0.80):
    if use > limit:
        return "위반"
    return "경고" if use >= warn * limit else "정상"

def judge_dur(d, lo, hi):
    if d < lo or d > hi:
        return "위반"
    band = (hi - lo) * 0.1
    return "경고" if d - lo < band or hi - d < band else "정상"

def shocks(iss, grp, bbb, dur):
    out = {k: v / 100 * LOSS[k] * AMT
           for k, v in zip(LOSS, (iss, grp, bbb))}
    return {**out, "금리 +100bp": dur * 0.01 * AMT}

print(f"듀레이션 5.5년(3~7) {judge_dur(5.5, 3, 7)}")
for name, use, lim in (("발행사", 8.5, 10), ("계열", 12, 15),
                       ("BBB 이하", 10.5, 10)):
    print(f"{name} {use}/{lim}%  소진 {use / lim:.0%}  {judge(use, lim)}")

now, full = shocks(8.5, 12, 10.5, 5.5), shocks(10, 15, 10, 7)
print("\n충격 손실(억원)   지금   한도까지 참")
for k in now:
    print(f"{k:<10} {now[k]:7.1f} {full[k]:7.1f}")
s = sum(now.values())
print(f"단순 합 {s:.1f}({s / AMT:.1%}), 한도까지 참 {sum(full.values()):.1f}")
print(f"발행사가 최대 계열 안에 있으면 {s - now['발행사']:.1f}")

print("\n감내 손실   발행사·계열  BBB 이하  듀레이션")
for tol in (0.03, 0.05, 0.10):
    print(f"{tol:>5.0%}      {tol / 0.6:6.1%}    {min(1, tol / 0.06):6.1%}"
          f"  {tol / 0.01:5.0f}년")
