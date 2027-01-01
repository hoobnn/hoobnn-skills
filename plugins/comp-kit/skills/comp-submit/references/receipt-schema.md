# 提交回执

将 [receipts.py](../assets/receipts.py) 放入项目 `src/` 后，用 `python src/receipts.py add receipt.json` 追加到 `docs/receipts.jsonl`。可在子命令前加 `--db <路径>` 指定台账。

```json
{
  "competition": "<赛题 slug>",
  "board": "A",
  "account": "<脱敏账号>",
  "submitted_at": "2026-09-16T23:21:08+08:00",
  "artifact": {
    "path": "submissions/<方案>/<文件>",
    "sha256": "<64 位十六进制>",
    "bytes": 9345164
  },
  "remote_readback": { "sha256_match": true },
  "quota": { "before": 3, "after": 2, "cumulative_left": null },
  "platform_record": { "visible": true, "note": "<平台提交 ID 或记录位置>" },
  "offline": { "delta": 0.0034, "ci_low": 0.0011, "exposure": 25, "domain_match": true },
  "preregistered_reading": { "anchor": 0.89330, "expect": "<各分数区间对应的判断>" },
  "remark": "<备注>"
}
```

- 投递前记录可用的离线证据和预期判读。投递后按实填写，未知值用 `null`。被拦截时注明未投，`submitted_at` 留空。
- 默认脚本要求赛题、榜单、时间、文件信息、回读一致和剩余额度减少一次。缺证或明确查不到目标榜记录（`platform_record.visible=false`）仍可登记，但标为不可验。若平台不提供回读或计次方式不同，按本题可核验的官方证据调整 `validate`。
- 出分后用 `receipts.py score <SHA 前缀或提交时间> --score <分数> [--verdict <判读>]` 唯一定位并回填。`receipts.py calibrate [--step <单步分辨率>]` 只汇总可验且已出分的记录，默认正差表示提升。评分越低越好时，按本题方向解释差值并调整统计。
