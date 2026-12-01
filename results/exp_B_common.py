"""B조 실험 공통 도구 (experiment.py의 run_one을 참고해 대국별 기록까지 남기도록 확장)."""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from pawnchess import BLACK, WHITE, Config, CountingGame, Game  # noqa: E402
from pawnchess.runner import play_game  # noqa: E402
from pawnchess.notation import format_move  # noqa: E402


def run_pair(config, make_a, make_b, n_games, seed_base=0):
    """색깔 교대로 n_games판. A는 짝수 판에서 백. 에이전트는 seed를 받아 설정마다 새로 만든다.

    반환: dict(요약) , list(대국별 기록)
    """
    game = CountingGame(Game(config))
    a, b = make_a(seed_base + 1), make_b(seed_base + 2)
    res = {"white": [0, 0], "black": [0, 0]}   # A 관점 [승, 패]
    ta, tb, plies, games = [], [], 0, []
    t0 = time.perf_counter()
    for i in range(n_games):
        a_white = i % 2 == 0
        rec = play_game(game, a if a_white else b, b if a_white else a)
        a_color = WHITE if a_white else BLACK
        for k, t in enumerate(rec.times):
            (ta if (k % 2 == 0) == a_white else tb).append(t)
        key = "white" if a_white else "black"
        win = rec.winner == a_color
        res[key][0 if win else 1] += 1
        plies += rec.plies
        games.append({"game": i, "a_color": key, "a_win": int(win), "plies": rec.plies,
                      "moves": " ".join(format_move(m) for m in rec.moves)})
    elapsed = time.perf_counter() - t0
    summ = {
        "n_games": n_games,
        "a_wins": res["white"][0] + res["black"][0],
        "a_win_rate": (res["white"][0] + res["black"][0]) / n_games,
        "a_white_w": res["white"][0], "a_white_l": res["white"][1],
        "a_black_w": res["black"][0], "a_black_l": res["black"][1],
        "mean_plies": plies / n_games,
        "ms_per_move_a": 1e3 * sum(ta) / max(1, len(ta)),
        "ms_per_move_b": 1e3 * sum(tb) / max(1, len(tb)),
        "nodes_result": game.result_calls,
        "elapsed_s": elapsed,
    }
    return summ, games


def write_csv(path, rows):
    if not rows:
        return
    keys = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def log(*a):
    print(*a, flush=True)
