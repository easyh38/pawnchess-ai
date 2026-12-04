"""6-4 깊이별 성능: alphabeta_adv depth=2..6 vs Random / vs 기본형 alphabeta_adv(depth 4)."""
import sys
from exp_B_common import Config, run_pair, write_csv, log
from pawnchess import RandomAgent
from pawnchess.agents import AlphaBetaAdvancedAgent

import os
N_GAMES = int(os.environ.get("N_GAMES", "100"))
SUF = os.environ.get("OUT_SUFFIX", "")
OPPONENTS = os.environ.get("OPPONENTS", "random,adv_d4").split(",")   # 예: OPPONENTS=adv_d4
rows = []
for n, depths in ((5, (2, 3, 4, 5, 6)), (6, (2, 3, 4, 5))):
    cfg = Config(n=n, rule="pawn")
    for d in depths:
        for opp_name, make_b in (("random", lambda sd: RandomAgent(sd)),
                                 ("adv_d4", lambda sd: AlphaBetaAdvancedAgent(depth=4, seed=sd))):
            if opp_name not in OPPONENTS:
                continue
            s, games = run_pair(cfg, lambda sd: AlphaBetaAdvancedAgent(depth=d, seed=sd), make_b,
                                N_GAMES, seed_base=1000 * n + 10 * d)
            s.update({"N": n, "depth": d, "opponent": opp_name,
                      "distinct_games": len({g["moves"] for g in games})})
            rows.append(s)
            log(f"N={n} d={d} vs {opp_name}: win {s['a_win_rate']:.2f} "
                f"(W {s['a_white_w']}/{s['a_white_w']+s['a_white_l']}, B {s['a_black_w']}/{s['a_black_w']+s['a_black_l']}) "
                f"{s['ms_per_move_a']:.2f} ms/move, distinct {s['distinct_games']}, {s['elapsed_s']:.1f}s")
write_csv(f"B_64_depth{SUF}.csv", rows)
