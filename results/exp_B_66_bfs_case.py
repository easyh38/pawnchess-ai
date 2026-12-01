"""6-6 보조: BFS가 진 대국 하나를 골라, 어느 수에서 강제 패배가 시작됐는지 찾는다.

판정: 각 국면에서 depth 8 알파베타(evaluate_advanced)로 BFS 쪽 값을 구해,
값이 '강제 패배'(<= -1)로 처음 바뀐 BFS의 수를 결정적 실수로 본다.
"""
import csv
from exp_B_common import Config, Game, log
from pawnchess import WHITE
from pawnchess.agents import AlphaBetaAdvancedAgent, BfsAgent
from pawnchess.notation import format_move, parse_move, render_board

cfg = Config(n=5, rule="pawn")
game = Game(cfg)
judge = AlphaBetaAdvancedAgent(depth=8)

def value(s, me):
    if game.is_terminal(s):
        return game.utility(s, me) * 1.1
    return judge.alphabeta(game, s, judge.depth, me, -float("inf"), float("inf"))

rows = list(csv.DictReader(open("B_66_games.csv", encoding="utf-8-sig")))
cands = [r for r in rows if r["B"] == "bfs" and r["A"] == "alphabeta_adv" and r["a_win"] == "1"]
cands += [r for r in rows if r["A"] == "bfs" and r["B"].startswith("alphabeta") and r["a_win"] == "0"]
# BFS가 백(유리한 색)일 때 진 판을 우선
def bfs_white(r):
    return (r["A"] == "bfs") == (r["a_color"] == "white")
cands.sort(key=lambda r: (not bfs_white(r), int(r["plies"])))
r = cands[0]
bfs_color = WHITE if bfs_white(r) else -WHITE
log(f"대국: {r['A']} vs {r['B']} game#{r['game']}, BFS={'백' if bfs_color == WHITE else '흑'}, {r['plies']}수")
log("기보:", r["moves"])

s = game.initial_state()
prev = value(s, bfs_color)

for k, mv in enumerate(r["moves"].split()):
    a = parse_move(mv, s)
    mover = game.to_move(s)
    before = s
    s = game.result(s, a)
    v = value(s, bfs_color)
    tag = "BFS" if mover == bfs_color else "상대"
    log(f"{k+1:2d}. {tag} {mv}: BFS 관점 값 {prev:+.3f} -> {v:+.3f}")
    if mover == bfs_color and prev > -1 and v <= -1:
        log("\n>>> 결정적 실수. 수를 두기 전 국면:")
        log(render_board(before, cfg))
        alts = []
        for b in game.actions(before):
            alts.append((value(game.result(before, b), bfs_color), format_move(b)))
        alts.sort(reverse=True)
        log("대안 수 (depth 8 값, BFS 관점):", ", ".join(f"{m} {x:+.3f}" for x, m in alts))
        log("수를 둔 뒤 국면:")
        log(render_board(s, cfg, last=a))
    prev = v
log("\n최종 국면:")
log(render_board(s, cfg, last=a))
