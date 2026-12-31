#!/usr/bin/env python3
"""单步分辨率标定（comp-kit / comp-experiment）。

测量单个预测变化对指标的影响。分辨率不直接反映统计显著性。

两种模式：

  analytic   按指标公式反解，只需样本数或 TP/FP/FN，几秒出数。
  empirical  拿一份 dev 预测，随机翻动 1 个单元后重算完整指标，取 |Δ| 分布。
             对 mAP、线级 F1 这类没有闭式解的指标用这个；通过 --metric / --perturb
             挂自定义函数，默认扰动是「单行标签换成另一个取值」。

用法：

  uv run python src/step_resolution.py analytic accuracy --n 141
  uv run python src/step_resolution.py analytic f1 --tp 2400 --fp 300 --fn 600
  uv run python src/step_resolution.py analytic macro-f1 --support normal:800,small:95,cracked:40
  uv run python src/step_resolution.py empirical --pred dev_pred.csv --true-col y --pred-col p \
      --metric macro_f1 --trials 300
  uv run python src/step_resolution.py empirical --pred dev_pred.csv --metric mymetrics:score \
      --perturb mymetrics:flip_one_instance --trials 200

若赛题有明确倍数要求，可在子命令前加 --gain-steps N，输出对应的 gate_min_gain。
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import sys
from pathlib import Path

# ----------------------------------------------------------------------
# 内置指标：签名 (y_true, y_pred) -> float。自定义用 --metric module:function。
# ----------------------------------------------------------------------


def _accuracy(y, p):
    return float((y == p).mean())


def _f1_binary(y, p, pos=1):
    tp = int(((y == pos) & (p == pos)).sum())
    fp = int(((y != pos) & (p == pos)).sum())
    fn = int(((y == pos) & (p != pos)).sum())
    return 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0


def _macro_f1(y, p):
    import numpy as np

    labels = np.unique(np.concatenate([y, p]))
    return float(np.mean([_f1_binary(y, p, c) for c in labels]))


BUILTIN = {"accuracy": _accuracy, "f1": _f1_binary, "macro_f1": _macro_f1}


def load_callable(spec: str):
    if spec in BUILTIN:
        return BUILTIN[spec]
    mod, _, fn = spec.partition(":")
    sys.path.insert(0, str(Path.cwd()))
    return getattr(importlib.import_module(mod), fn)


# ----------------------------------------------------------------------
# analytic
# ----------------------------------------------------------------------


def analytic(args) -> dict:
    if args.metric == "accuracy":
        if args.n is None or args.n < 1:
            raise SystemExit("accuracy 需要正整数 --n")
        step = 1.0 / args.n
        return {"mode": "analytic/accuracy", "n": args.n, "step": step}

    if args.metric == "f1":
        tp, fp, fn = args.tp, args.fp, args.fn
        if any(n is None or n < 0 for n in (tp, fp, fn)) or tp + fp + fn == 0:
            raise SystemExit("f1 需要非负整数 --tp、--fp、--fn，且至少一项为正")
        base = 2 * tp / (2 * tp + fp + fn)
        moves = {"+FP": 2 * tp / (2 * tp + fp + 1 + fn) - base}
        if fn:
            moves["FN→TP"] = 2 * (tp + 1) / (2 * tp + fp + fn + 1) - base
        if tp:
            moves["TP→FN"] = 2 * (tp - 1) / (2 * tp + fp + fn - 1) - base
        if fp and 2 * tp + fp + fn > 1:
            moves["−FP"] = 2 * tp / (2 * tp + fp - 1 + fn) - base
        step = max(abs(v) for v in moves.values())
        return {"mode": "analytic/f1", "base_f1": base, "moves": moves,
                "note": "取所列改动中最大的绝对分差", "step": step}

    if args.metric == "macro-f1":
        try:
            support = {k: int(v) for k, v in (kv.split(":") for kv in (args.support or "").split(","))}
        except ValueError:
            raise SystemExit("macro-f1 需要 --support 类别:数量,类别:数量") from None
        f = args.assumed_f1
        if not 0 <= f <= 1 or min(support.values()) < 1:
            raise SystemExit("类别样本数应为正整数，--assumed-f1 应在 [0, 1] 内")
        per_class = {}
        for c, n in support.items():
            tp = n * f
            e = n - tp                            # 假设 fp = fn = e，使该类 F1 = f
            # 固定 FP，优先模拟 FN→TP。剩余 FN 不足一例时反向估计；
            # 若只有一例且 TP、FN 都是分数，比较 TP=0 和 TP=1。
            lo = tp if e >= 1 else max(0.0, tp - 1)
            hi = lo + 1
            difference = 2 * hi / (n + hi + e) - 2 * lo / (n + lo + e)
            per_class[c] = {"support": n, "flip_one": difference / len(support)}
        step_max = max(v["flip_one"] for v in per_class.values())
        step_min = min(v["flip_one"] for v in per_class.values())
        return {"mode": "analytic/macro-f1", "assumed_per_class_f1": f, "per_class": per_class,
                "note": "初始假设 FP=FN。固定 FP，估算 TP 增减一例的绝对分差，未计入其他类的联动",
                "step_range": [step_min, step_max], "step": step_max}

    raise SystemExit(f"analytic 不支持 {args.metric}")


# ----------------------------------------------------------------------
# empirical
# ----------------------------------------------------------------------


def default_perturb(df, rng, true_col, pred_col):
    """翻动一行：预测对的改成随机错标签，预测错的改成正确标签。"""
    out = df.copy()
    i = rng.integers(len(out))
    labels = out[true_col].unique()
    y, p = out.iloc[i][true_col], out.iloc[i][pred_col]
    if p == y and len(labels) > 1:
        out.iat[i, out.columns.get_loc(pred_col)] = rng.choice(labels[labels != y])
    else:
        out.iat[i, out.columns.get_loc(pred_col)] = y
    return out


def empirical(args) -> dict:
    import numpy as np
    import pandas as pd

    df = pd.read_csv(args.pred)
    columns = [args.true_col, args.pred_col]
    if args.trials < 1 or set(columns) - set(df.columns) or df.empty or df[columns].isna().any().any():
        raise SystemExit("empirical 需要正整数 --trials 和非空的真值、预测列")
    metric = load_callable(args.metric)
    perturb = load_callable(args.perturb) if args.perturb else None
    rng = np.random.default_rng(args.seed)

    def score(d):
        value = float(metric(d[args.true_col].to_numpy(), d[args.pred_col].to_numpy()))
        if not math.isfinite(value):
            raise SystemExit("指标含非有限值，请核对评分函数")
        return value

    base = score(df)
    deltas = []
    for _ in range(args.trials):
        d = perturb(df, rng) if perturb else default_perturb(df, rng, args.true_col, args.pred_col)
        deltas.append(abs(score(d) - base))
    deltas = np.array(deltas)
    step = float(np.median(deltas))
    return {
        "mode": "empirical", "n_rows": len(df), "base_metric": base, "trials": args.trials,
        "abs_delta": {"median": step, "p95": float(np.percentile(deltas, 95)),
                      "max": float(deltas.max())},
        "note": "step 取当前扰动样本绝对分差的中位数",
        "step": step,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="单步分辨率标定（comp-kit）")
    sub = ap.add_subparsers(dest="mode", required=True)

    a = sub.add_parser("analytic")
    a.add_argument("metric", choices=["accuracy", "f1", "macro-f1"])
    a.add_argument("--n", type=int, help="accuracy：样本数")
    a.add_argument("--tp", type=int); a.add_argument("--fp", type=int); a.add_argument("--fn", type=int)
    a.add_argument("--support", help="macro-f1：各类样本数，如 A:800,B:95")
    a.add_argument("--assumed-f1", type=float, default=0.8, help="macro-f1：假设的各类 F1 水平")

    e = sub.add_parser("empirical")
    e.add_argument("--pred", type=Path, required=True, help="dev 预测 CSV")
    e.add_argument("--true-col", default="y_true"); e.add_argument("--pred-col", default="y_pred")
    e.add_argument("--metric", required=True, help="accuracy | f1 | macro_f1 | module:function")
    e.add_argument("--perturb", default=None, help="module:function(df, rng) -> df，自定义扰动")
    e.add_argument("--trials", type=int, default=200); e.add_argument("--seed", type=int, default=0)

    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--gain-steps", type=float, help="按赛题指定增益要求的步数")
    args = ap.parse_args()
    res = analytic(args) if args.mode == "analytic" else empirical(args)
    # 保留原有 JSON 字段，不按固定倍数推断差异是否真实。
    res.update(noise=None, weak=None, real=None, gate_min_gain=None)
    if args.gain_steps is not None:
        if not math.isfinite(args.gain_steps) or args.gain_steps <= 0 or res["step"] <= 0:
            ap.error("设定增益阈值需要正数 --gain-steps 和非零单步分辨率")
        res["gate_min_gain"] = args.gain_steps * res["step"]
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if args.out:
        args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
