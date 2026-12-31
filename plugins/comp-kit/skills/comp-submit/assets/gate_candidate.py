#!/usr/bin/env python3
"""冲榜候选准入脚手架。按题目定制锚点、阈值、measure_dev 和 measure_exposure。

python src/gate_candidate.py --dev-pred result.json --package output.csv --out verdict.json
python src/gate_candidate.py --regression

候选通过或回归符合预期返回 0，拒绝或回归失败返回 1，缺配置或输入返回 2。
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# 示例采用主指标越大越好、瓶颈损失越小越好、代价侧得分越大越好。按赛题取舍。
ANCHOR = {
    "package": "submissions/<锚点方案>/<文件>",
    "online_score": None,
    "dev_metric": None,
    "bottleneck_metric": None,
    "cost_metric": None,
}
STEP_RESOLUTION = None   # 如有标定，可用它估算 MIN_GAIN
MIN_GAIN = None          # 主指标增益下限
MIN_EXPOSURE = None      # 最少改动的预测单元数
COST_UNIT_SENSITIVITY = 0.0
BOTTLENECK_TOLERANCE = 0.0


def measure_dev(cand_dev_path: Path) -> dict:
    """返回 dev_metric、bottleneck_metric、cost_metric，可附配对差值的置信下界 ci_low。"""
    raise NotImplementedError("请实现 measure_dev，按锚点口径计算离线指标")


def measure_exposure(cand_pkg: Path, anchor_pkg: Path) -> dict:
    """返回 changed、total 和可选的 flows，与 exposure.py 输出一致。"""
    raise NotImplementedError("请实现 measure_exposure，比较候选与锚点的预测")


def measure_format(cand_pkg: Path) -> bool:
    checker = Path(__file__).with_name("check_submission.py")
    proc = subprocess.run([sys.executable, str(checker), str(cand_pkg.resolve())],
                          cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode not in (0, 1):
        raise ValueError(proc.stderr.strip() or "无法运行格式校验器")
    if proc.returncode:
        print(proc.stdout or proc.stderr, file=sys.stderr)
    return proc.returncode == 0


def gate_direction(dev: dict) -> tuple[bool, dict]:
    delta = dev["bottleneck_metric"] - ANCHOR["bottleneck_metric"]
    return delta <= BOTTLENECK_TOLERANCE, {
        "delta_bottleneck": delta, "rule": f"瓶颈损失增量 ≤ {BOTTLENECK_TOLERANCE}",
        "why": "检查总分提升是否掩盖瓶颈恶化",
    }


def gate_main(dev: dict) -> tuple[bool, dict]:
    delta = dev["dev_metric"] - ANCHOR["dev_metric"]
    ci_low = dev.get("ci_low")
    ok = delta >= MIN_GAIN and (ci_low is None or ci_low > 0)
    return ok, {
        "delta_dev": delta, "min_gain": MIN_GAIN, "ci_low": ci_low,
        "rule": f"同口径增益 ≥ {MIN_GAIN}，提供置信区间时下界 > 0",
        "why": "对照预先选定的最小有效增益",
    }


def gate_veto(dev: dict) -> tuple[bool, dict]:
    delta = dev["cost_metric"] - ANCHOR["cost_metric"]
    return delta >= -COST_UNIT_SENSITIVITY, {
        "delta_cost": delta, "allowed": -COST_UNIT_SENSITIVITY,
        "rule": f"代价侧得分下降 ≤ {COST_UNIT_SENSITIVITY}",
        "why": "检查其他维度的代价是否可接受",
    }


def gate_exposure(exp: dict) -> tuple[bool, dict]:
    if not 0 <= exp["changed"] <= exp["total"] or exp["total"] <= 0:
        raise ValueError("预测单元计数无效")
    return exp["changed"] >= MIN_EXPOSURE, {
        "changed": exp["changed"], "total": exp["total"], "min": MIN_EXPOSURE,
        "flows": exp.get("flows", {}), "rule": f"预测改动单元数 ≥ {MIN_EXPOSURE}",
        "why": "检查线上能否观测到差异",
    }


def run_gates(dev_path: Path, pkg_path: Path, anchor_pkg: Path) -> dict:
    for name, path in [("--dev-pred", dev_path), ("--package", pkg_path), ("锚点包", anchor_pkg)]:
        if path is None or not path.exists():
            raise ValueError(f"缺少{name}文件或目录：{path}")
    metrics = ("dev_metric", "bottleneck_metric", "cost_metric")
    limits = [MIN_GAIN, MIN_EXPOSURE, COST_UNIT_SENSITIVITY, BOTTLENECK_TOLERANCE]
    values = limits + [ANCHOR[k] for k in metrics]
    if not all(v is not None and math.isfinite(v) for v in values):
        raise ValueError("请按赛题配置锚点指标与阈值")
    verdicts = {"format": {"pass": measure_format(pkg_path), "rule": "check_submission.py 全 PASS"}}
    result = {"admitted": False, "anchor": {**ANCHOR, "package": str(anchor_pkg)}, "gates": verdicts}
    if not verdicts["format"]["pass"]:
        return result
    dev = measure_dev(dev_path)
    values = [dev.get(k) for k in metrics]
    if dev.get("ci_low") is not None:
        values.append(dev["ci_low"])
    if not all(v is not None and math.isfinite(v) for v in values):
        raise ValueError("离线指标或置信下界无效")
    for name, fn in [("direction", gate_direction), ("main", gate_main), ("veto", gate_veto)]:
        ok, detail = fn(dev)
        verdicts[name] = {"pass": ok, **detail}
    ok, detail = gate_exposure(measure_exposure(pkg_path, anchor_pkg))
    verdicts["exposure"] = {"pass": ok, **detail}
    result["admitted"] = all(v["pass"] for v in verdicts.values())
    return result


REGRESSION = [
    # {"dev": "models/<run>/result.json", "pkg": "submissions/<x>/<文件>",
    #  "online_delta": -0.029, "expect_admitted": False, "note": "总分涨但瓶颈恶化"},
]


def main() -> int:
    ap = argparse.ArgumentParser(description="冲榜候选准入（comp-kit）")
    ap.add_argument("--dev-pred", type=Path, help="同口径 dev 预测或指标文件")
    ap.add_argument("--package", type=Path, help="实际候选包")
    ap.add_argument("--anchor-package", type=Path, default=Path(ANCHOR["package"]))
    ap.add_argument("--out", type=Path, help="verdict JSON 输出路径")
    ap.add_argument("--regression", action="store_true", help="运行历史候选回归")
    args = ap.parse_args()

    try:
        if args.regression:
            if not REGRESSION:
                ap.error("REGRESSION 为空，请先添加历史候选")
            bad = 0
            for case in REGRESSION:
                if not case.get("dev") or not case.get("pkg"):
                    ap.error("每个回归用例都需要 dev 和 pkg")
                v = run_gates(Path(case["dev"]), Path(case["pkg"]), args.anchor_package)
                # 错包被格式拦截不能证明候选判据有效。
                ok = v["gates"]["format"]["pass"] and v["admitted"] == case["expect_admitted"]
                bad += not ok
                print(f"[{'PASS' if ok else 'FAIL'}] {case['note']} → admitted={v['admitted']}")
            print(f"回归 {len(REGRESSION) - bad}/{len(REGRESSION)} 通过")
            return 1 if bad else 0

        if args.dev_pred is None or args.package is None:
            ap.error("候选准入需要 --dev-pred 和 --package")
        verdict = run_gates(args.dev_pred, args.package, args.anchor_package)
    except (ValueError, OSError, NotImplementedError) as exc:
        ap.error(str(exc))

    for name, v in verdict["gates"].items():
        print(f"[{'PASS' if v['pass'] else 'FAIL'}] {name}: {v['rule']}")
    print("ADMITTED" if verdict["admitted"] else "REJECTED")
    if args.out:
        args.out.write_text(json.dumps(verdict, ensure_ascii=False, indent=2))
    return 0 if verdict["admitted"] else 1


if __name__ == "__main__":
    sys.exit(main())
