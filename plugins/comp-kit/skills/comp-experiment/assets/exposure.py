#!/usr/bin/env python3
"""暴露度与流向分解（comp-kit / comp-experiment）。

按唯一 ID 对齐候选、锚点与可选真值，统计改动数量和方向。
JSON 的 changed / total / flows 可供 gate_candidate.measure_exposure 使用。

用法：

  uv run python src/exposure.py --cand submissions/x/output.csv --anchor submissions/anchor/output.csv \
      --id-col id --pred-col label
  # 带 dev 真值时做流向定价（cand / anchor 与 truth 按 id 对齐）
  uv run python src/exposure.py --cand dev_cand.csv --anchor dev_anchor.csv --truth dev_truth.csv \
      --id-col id --pred-col label --true-col y --step 0.00709 --out exposure.json
  # 数值预测：|差| > tol 算改动
  uv run python src/exposure.py --cand a.csv --anchor b.csv --id-col id --pred-col score --tol 1e-6

真值用于计算分类的净答对数。仅在单步增益近似恒定时用 --step 估算分差。
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path


def main() -> int:
    import pandas as pd

    ap = argparse.ArgumentParser(description="暴露度与流向分解（comp-kit）")
    ap.add_argument("--cand", type=Path, required=True)
    ap.add_argument("--anchor", type=Path, required=True, help="线上锚点包（不是离线基线）")
    ap.add_argument("--truth", type=Path, default=None, help="dev 真值，有则做流向定价")
    ap.add_argument("--id-col", default="id")
    ap.add_argument("--pred-col", default="label")
    ap.add_argument("--true-col", default="y_true")
    ap.add_argument("--tol", type=float, default=None, help="数值预测的改动阈值")
    ap.add_argument("--step", type=float, default=None, help="单步分辨率，用于给流向定价")
    ap.add_argument("--noise-band", type=int, help="按赛题指定净答对数的绝对值阈值")
    ap.add_argument("--min-exposure", type=int, default=None, help="暴露度门槛（可选，只用于判读）")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    if args.tol is not None and (not math.isfinite(args.tol) or args.tol < 0):
        ap.error("--tol 应为非负有限值")
    if args.step is not None and (not math.isfinite(args.step) or args.step <= 0):
        ap.error("--step 应为正有限值")
    if any(t is not None and t < 0 for t in (args.noise_band, args.min_exposure)):
        ap.error("--noise-band 和 --min-exposure 应为非负整数")

    def read(path, column):
        data = pd.read_csv(path, dtype={args.id_col: str})
        if column == args.id_col or {column, args.id_col} - set(data.columns):
            ap.error(f"{path} 需要不同的 ID 列 {args.id_col} 和数据列 {column}")
        if data.empty or data[[args.id_col, column]].isna().any().any() or data[args.id_col].duplicated().any():
            ap.error(f"{path} 需要非空数据、唯一 ID 和完整取值")
        return data.set_index(args.id_col)[column]

    df = pd.DataFrame({"anchor": read(args.anchor, args.pred_col), "cand": read(args.cand, args.pred_col)})
    if df.isna().any().any():
        ap.error("候选与锚点的 ID 集合不一致")

    if args.tol is not None:
        import numpy as np
        df = df.apply(pd.to_numeric, errors="coerce")
        if not np.isfinite(df.to_numpy()).all():
            ap.error("--tol 需要有限的数值预测")
        changed_mask = (df["cand"] - df["anchor"]).abs() > args.tol
        df["flow"] = ["up" if c > a else "down" for c, a in zip(df["cand"], df["anchor"])]
    else:
        changed_mask = df["cand"] != df["anchor"]
        df["flow"] = df["anchor"].astype(str) + "->" + df["cand"].astype(str)

    changed = df[changed_mask]
    flows = Counter(changed["flow"])
    res = {
        "changed": int(changed_mask.sum()),
        "total": int(len(df)),
        "ids_missing_one_side": 0,
        "flows": dict(flows.most_common()),
    }
    if args.min_exposure is not None:
        res["exposure_pass"] = res["changed"] >= args.min_exposure

    if args.truth is not None:
        truth = read(args.truth, args.true_col)
        if len(truth) != len(df) or not df.index.isin(truth.index).all():
            ap.error("真值与预测的 ID 集合不一致")
        ch = changed.copy()
        labels = truth.reindex(ch.index)
        ch["gain"] = (ch["cand"] == labels).astype(int) - (ch["anchor"] == labels).astype(int)
        per_flow = []
        for flow, g in ch.groupby("flow"):
            net = int(g["gain"].sum())
            row = {"flow": flow, "n": int(len(g)), "became_correct": int((g["gain"] == 1).sum()),
                   "became_wrong": int((g["gain"] == -1).sum()), "net_equiv_instances": net,
                   "noise_band": None if args.noise_band is None else abs(net) <= args.noise_band}
            if args.step:
                row["priced_delta"] = net * args.step
            per_flow.append(row)
        per_flow.sort(key=lambda r: r["net_equiv_instances"])
        net_total = int(ch["gain"].sum())
        res["per_flow"] = per_flow
        res["net_equiv_instances"] = net_total
        res["noise_band"] = None if args.noise_band is None else abs(net_total) <= args.noise_band
        if args.step:
            res["priced_delta_total"] = net_total * args.step
            res["priced_delta_in_steps"] = float(net_total)

    print(f"暴露度 {res['changed']}/{res['total']}")
    for flow, n in list(flows.most_common())[:10]:
        print(f"  {flow}: {n}")
    if "per_flow" in res:
        print("流向定价（按净等效实例升序）：")
        for r in res["per_flow"]:
            tag = "  [噪声带内]" if r["noise_band"] else ""
            price = f"  ≈ {r['priced_delta']:+.5f}" if "priced_delta" in r else ""
            print(f"  {r['flow']}: n={r['n']} 对{r['became_correct']} 错{r['became_wrong']} "
                  f"净{r['net_equiv_instances']:+d}{price}{tag}")
        print(f"净等效实例 {res['net_equiv_instances']:+d}"
              + (f"，定价 {res['priced_delta_total']:+.5f}" if "priced_delta_total" in res else ""))
    if args.out:
        args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
