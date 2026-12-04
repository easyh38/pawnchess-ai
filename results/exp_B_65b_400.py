"""6-5(b) 가중치 조정 400판 재실험 (N=5 pawn, depth 4, 색깔 교대 → 색깔별 200판).

기존 100판 실험(exp_B_65_eval.py)과 같은 9개 설정. 변형은 하나씩 차례로 실행한다(시간 측정 오염 방지).
seed_base = 3000 + 10*j (기존 600+10*j와 겹치지 않음).
"""
import math
from exp_B_common import Config, run_pair, write_csv, log
from pawnchess.agents import AlphaBetaAdvancedAgent, ADV_EVAL_WEIGHTS

import os
N_GAMES = int(os.environ.get("N_GAMES", "400"))
OUT = os.environ.get("OUT_FILE", "B_65b_weights_400.csv")
HALF = N_GAMES // 2
cfg = Config(n=5, rule="pawn")
base = lambda sd: AlphaBetaAdvancedAgent(depth=4, seed=sd)

variants = [("default(self-play)", {})]
variants += [(f"{k}=0", {k: 0.0}) for k in ADV_EVAL_WEIGHTS]
variants += [("frontier0.35,mobility0", {"frontier": 0.35, "mobility": 0.0}),
             ("passed0.25,mobility0", {"passed": 0.25, "mobility": 0.0}),
             ("material0.40,mobility0", {"material": 0.40, "mobility": 0.0})]

rows = []
for j, (name, w) in enumerate(variants):
    s, games = run_pair(cfg, lambda sd: AlphaBetaAdvancedAgent(depth=4, seed=sd, weights=w), base,
                        N_GAMES, seed_base=3000 + 10 * j)
    merged = dict(ADV_EVAL_WEIGHTS, **w)
    p = s["a_win_rate"]
    se0 = math.sqrt(0.25 / N_GAMES)                 # H0: p = 0.5
    z = (p - 0.5) / se0
    pval = math.erfc(abs(z) / math.sqrt(2))          # 양측
    ci = 1.96 * math.sqrt(p * (1 - p) / N_GAMES)     # 관측 p 기준 95% CI 반폭
    row = {"variant": name, **{f"w_{k}": v for k, v in merged.items()},
           "w_abs_sum": round(sum(abs(v) for v in merged.values()), 3),
           "distinct_games": len({g["moves"] for g in games}),
           "ci95_halfwidth": round(ci, 4), "z_vs_50": round(z, 3), "p_two_sided": pval, **s}
    rows.append(row)
    log(f"{name}: win {p:.4f} ±{ci:.3f} (W {s['a_white_w']}/{HALF}, B {s['a_black_w']}/{HALF}) z={z:+.2f} p={pval:.4g} "
        f"ms A {s['ms_per_move_a']:.2f} / B {s['ms_per_move_b']:.2f}, distinct {row['distinct_games']}, {s['elapsed_s']:.0f}s")

# 다중 비교 보정: 기준선 제외 변형 8개, Holm–Bonferroni (α = 0.05)
fam = sorted((r for r in rows if r["variant"] != "default(self-play)"), key=lambda r: r["p_two_sided"])
m = len(fam)
still = True
for i, r in enumerate(fam):
    r["holm_threshold"] = 0.05 / (m - i)
    still = still and r["p_two_sided"] < r["holm_threshold"]
    r["holm_significant"] = int(still)
    r["bonferroni_significant"] = int(r["p_two_sided"] < 0.05 / m)
rows[0].update({"holm_threshold": "", "holm_significant": "", "bonferroni_significant": ""})
write_csv(OUT, rows)
log(f"saved {OUT}")
