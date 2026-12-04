"""6-5 평가 함수 비교와 가중치 조정 (N=5 pawn, depth 4, 100판 색깔 교대)."""
from exp_B_common import Config, run_pair, write_csv, log
from pawnchess.agents import AlphaBetaAdvancedAgent, AlphaBetaEvalAgent, ADV_EVAL_WEIGHTS

import os
N_GAMES = int(os.environ.get("N_GAMES", "100"))
SUF = os.environ.get("OUT_SUFFIX", "")
ONLY_A = os.environ.get("ONLY_A") == "1"
cfg = Config(n=5, rule="pawn")
base = lambda sd: AlphaBetaAdvancedAgent(depth=4, seed=sd)

# (a) alphabeta_eval vs alphabeta_adv
s, games = run_pair(cfg, lambda sd: AlphaBetaEvalAgent(depth=4, seed=sd), base, N_GAMES, seed_base=500)
s.update({"A": "alphabeta_eval", "B": "alphabeta_adv", "distinct_games": len({g["moves"] for g in games})})
write_csv(f"B_65a_eval_vs_adv{SUF}.csv", [s])
write_csv(f"B_65a_games{SUF}.csv", games)
log("(a)", s)
if ONLY_A:
    raise SystemExit

# (b) 한 번에 한 항목만 바꾼 변형 vs 기본 가중치
variants = [("default(자기대국)", {})]
variants += [(f"{k}=0", {k: 0.0}) for k in ADV_EVAL_WEIGHTS]
variants += [("frontier0.35,mobility0", {"frontier": 0.35, "mobility": 0.0}),
             ("passed0.25,mobility0", {"passed": 0.25, "mobility": 0.0}),
             ("material0.40,mobility0", {"material": 0.40, "mobility": 0.0})]
rows = []
for j, (name, w) in enumerate(variants):
    s, games = run_pair(cfg, lambda sd: AlphaBetaAdvancedAgent(depth=4, seed=sd, weights=w), base,
                        N_GAMES, seed_base=600 + 10 * j)
    merged = dict(ADV_EVAL_WEIGHTS, **w)
    s = {"variant": name, **{f"w_{k}": v for k, v in merged.items()},
         "w_abs_sum": round(sum(abs(v) for v in merged.values()), 3),
         "distinct_games": len({g["moves"] for g in games}), **s}
    rows.append(s)
    log(f"{name}: win {s['a_win_rate']:.2f} (W {s['a_white_w']}/50, B {s['a_black_w']}/50) "
        f"{s['ms_per_move_a']:.2f} ms, distinct {s['distinct_games']}")
write_csv(f"B_65b_weights{SUF}.csv", rows)
