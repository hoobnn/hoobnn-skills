# 文献检索

```sh
python scripts/hybrid_scholar.py --query "robust optimization vehicle routing" --limit 10 --json
```

查询词会发往 OpenAlex 与 AnySearch，使用可公开的技术术语，去除保密题面、原始数据和身份信息。单源可选 `--openalex-only` 或 `--anysearch-only`。AnySearch 鉴权读取 `ANYSEARCH_API_KEY`。

- 年份、领域、最低引用量筛选只作用于 OpenAlex。多关键词检索会过滤命中不足两个有效词的记录，结果过少时可简化查询。
- `sources` 记录来源，`cross_validated` 仅表示两源匹配。引用前到 DOI 或出版方核对版本与著录信息，论点要有原文依据。
