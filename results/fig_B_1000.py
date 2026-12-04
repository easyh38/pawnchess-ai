"""6-4, 6-5(b) 1000판 재실험 그래프 (fig_B.py / fig_B_400.py와 같은 스타일).
입력: B_64_depth_1000.csv (+ 비교용 B_64_depth.csv), B_65b_weights_1000.csv (+ 비교용 B_65b_weights_400.csv)
출력: figures/fig_6_4_depth_1000.png, figures/fig_6_5_weights_1000.png
실행: results 폴더에서  python fig_B_1000.py
"""
import csv
import math
import os
from decimal import ROUND_HALF_UP, Decimal

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, PercentFormatter  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT, TEXT2, GRID, BAND, BASE_GRAY = "#191919", "#666666", "#e6e6e6", "#ececec", "#9c9c9c"
SIZE, DPI = (6.5, 3.8), 200

plt.rcParams.update({
    "font.family": "Malgun Gothic", "axes.unicode_minus": False, "font.size": 9,
    "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TEXT, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False, "axes.titlesize": 10,
    "axes.titleweight": "bold",
})


def read(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def pct1(wins, n):  # 승수/판수 → 사사오입 소수 한 자리 문자열
    return (Decimal(int(wins) * 100) / Decimal(int(n))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=DPI)
    plt.close(fig)
    print("saved", name)


# ---------- 6-4 깊이별 성능 (vs adv_d4, 1000판) ----------
rows = read("B_64_depth_1000.csv")
if rows:
    rows = [r for r in rows if r["opponent"] == "adv_d4"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=SIZE)
    ax1.axhline(0.5, color="#999999", lw=1, ls="--", zorder=1)
    markers = {5: "o", 6: "s"}
    all_depths = sorted({int(r["depth"]) for r in rows})
    for i, n in enumerate((5, 6)):
        rs = sorted((r for r in rows if int(r["N"]) == n), key=lambda r: int(r["depth"]))
        d = [int(r["depth"]) for r in rs]
        wr = [float(r["a_win_rate"]) for r in rs]
        ng = [int(r["n_games"]) for r in rs]
        ci = [1.96 * math.sqrt(p * (1 - p) / k) for p, k in zip(wr, ng)]
        ms = [float(r["ms_per_move_a"]) for r in rs]
        ax1.errorbar(d, wr, yerr=ci, fmt="-" + markers[n], color=C[i], lw=2, ms=6, capsize=3,
                     elinewidth=1, label=f"N={n}", zorder=3)
        ax2.plot(d, ms, "-" + markers[n], color=C[i], lw=2, ms=6, label=f"N={n}", zorder=3)
        for x, y, r in zip(d, wr, rs):
            other = [float(o["a_win_rate"]) for o in rows if int(o["N"]) != n and int(o["depth"]) == x]
            above = not other or y >= other[0]
            ax1.annotate(f"{pct1(r['a_wins'], r['n_games'])}%", (x, y), textcoords="offset points",
                         xytext=(0, 13 if above else -22), ha="center", fontsize=7.5, color=C[i],
                         fontweight="bold")
        for x, y in zip(d, ms):
            off, ha = ((7, -11), "left") if n == 5 else ((-7, 3), "right")
            ax2.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=off, ha=ha, fontsize=7.5)
    ax1.set_ylim(0, 1)
    ax1.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax1.set_ylabel("vs adv_d4 승률 (오차 막대: 95% CI)")
    ax1.set_title("승률 (d=4는 자기대국)")
    ax1.legend(loc="upper left", fontsize=7.5)
    ax2.set_yscale("log")
    ax2.set_ylim(0.5, 200)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax2.set_ylabel("수당 시간 (ms, 로그 축)")
    ax2.set_title("수당 시간 (단독 실행)")
    ax2.legend(loc="upper left", fontsize=7.5)
    for ax in (ax1, ax2):
        ax.set_xticks(all_depths)
        ax.set_xlabel("탐색 깊이 depth")
        ax.set_xlim(min(all_depths) - 0.6, max(all_depths) + 0.6)
    fig.suptitle("6-4 깊이별 성능: alphabeta_adv(depth d) vs alphabeta_adv(depth 4), 각 1000판",
                 fontsize=10, fontweight="bold")
    save(fig, "fig_6_4_depth_1000.png")

# ---------- 6-5(b) 가중치 변형 (1000판, 400판 참고 ◇) ----------
rows = read("B_65b_weights_1000.csv")
if rows:
    def key(v):
        return "default" if v.startswith("default") else v

    names = {
        "default": "기본 (자기대국)", "material=0": "material = 0", "advance=0": "advance = 0",
        "frontier=0": "frontier = 0", "passed=0": "passed = 0", "mobility=0": "mobility = 0",
        "frontier0.35,mobility0": "강화안 1: frontier 0.35, mobility 0",
        "passed0.25,mobility0": "강화안 2: passed 0.25, mobility 0",
        "material0.40,mobility0": "강화안 3: material 0.40, mobility 0",
    }
    old = {key(r["variant"]): float(r["a_win_rate"]) for r in (read("B_65b_weights_400.csv") or [])}
    labels, wr, ci, colors, ref, pct = [], [], [], [], [], []
    for r in rows:
        k = key(r["variant"])
        labels.append(names.get(k, r["variant"]))
        wr.append(float(r["a_win_rate"]))
        pct.append(pct1(r["a_wins"], r["n_games"]))
        ci.append(float(r["ci95_halfwidth"]))
        ref.append(old.get(k))
        colors.append(BASE_GRAY if k == "default" else (C[1] if r["holm_significant"] == "1" else C[0]))
    ngames = rows[0]["n_games"]

    fig, ax = plt.subplots(figsize=SIZE)
    y = list(range(len(rows)))[::-1]
    ax.axvline(0.5, color="#999999", lw=1, ls="--", zorder=1)
    bars = ax.barh(y, wr, 0.62, color=colors, edgecolor="white", linewidth=1, zorder=2)
    ax.errorbar(wr, y, xerr=ci, fmt="none", ecolor=TEXT, elinewidth=1, capsize=2.5, zorder=3)
    ax.scatter([v for v in ref if v is not None], [yy for yy, v in zip(y, ref) if v is not None],
               marker="D", s=24, facecolor="white", edgecolor="#555555", linewidth=1.2, zorder=4)
    for b, v, e, o, pc in zip(bars, wr, ci, ref, pct):
        ax.text(max(v + e, o or 0) + 0.015, b.get_y() + b.get_height() / 2, f"{pc}%", va="center",
                fontsize=8, color=TEXT, zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 0.75)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.grid(axis="x", color=GRID)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("vs 기본 alphabeta_adv 승률 (오차 막대: 95% CI)")
    ax.set_title(f"6-5 평가 함수 가중치 변형별 승률 (vs 기본형, N=5, depth 4, {ngames}판)", loc="right")
    handles = [
        Patch(color=C[0], label=f"{ngames}판 승률"),
        Patch(color=C[1], label="Holm 보정 후 유의"),
        Patch(color=BASE_GRAY, label="기준선 (자기대국)"),
        Line2D([], [], marker="D", ls="none", mfc="white", mec="#555555", mew=1.2, ms=5, label="400판 승률 (참고)"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.35, -0.16), ncols=4, fontsize=7.5)
    save(fig, "fig_6_5_weights_1000.png")
