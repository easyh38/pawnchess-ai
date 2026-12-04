"""1000판 재실험 러너: 실험을 하나씩 순서대로 실행한다 (시간 측정 오염 방지).
진행 상황은 run_1000_status.txt, 각 실험 출력은 *_1000.log 에 남는다.
실행: results 폴더에서  python run_1000.py
"""
import datetime
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = [
    ("B_65a", "exp_B_65_eval.py", {"OUT_SUFFIX": "_1000", "ONLY_A": "1"}, "B_65a_1000.log"),
    ("B_65b", "exp_B_65b_400.py", {"OUT_FILE": "B_65b_weights_1000.csv"}, "B_65b_1000.log"),
    ("B_64", "exp_B_64_depth.py", {"OUT_SUFFIX": "_1000", "OPPONENTS": "adv_d4"}, "B_64_1000.log"),
    ("B_66", "exp_B_66_league.py", {"OUT_SUFFIX": "_1000"}, "B_66_1000.log"),
]


def status(msg):
    with open(os.path.join(HERE, "run_1000_status.txt"), "a", encoding="utf-8") as f:
        f.write(f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}\n")


for name, script, extra, logname in JOBS:
    env = dict(os.environ, N_GAMES="1000", PYTHONIOENCODING="utf-8", **extra)
    status(f"start {name}")
    with open(os.path.join(HERE, logname), "w", encoding="utf-8") as log:
        rc = subprocess.call([sys.executable, script], cwd=HERE, env=env, stdout=log, stderr=subprocess.STDOUT)
    status(f"end {name} exit={rc}")
status("DONE")
