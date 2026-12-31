"""Prepare an unlabeled multi-skill routing exercise or score ID/name pairs."""

import argparse
import json
import random
from pathlib import Path

from scripts.utils import parse_skill_md


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path, nargs="?", help="one '<id> <skill-name or ->' per line")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    descriptions = {}
    cases = []
    for path in sorted((root / "plugins").glob("*/skills/*/SKILL.md")):
        name, description, _ = parse_skill_md(path.parent)
        if not description or name != path.parent.name or name in descriptions:
            parser.error(f"Invalid or duplicate skill: {path}")
        descriptions[name] = description

    for path in sorted((root / "evals/trigger").glob("*.json")):
        if path.stem not in descriptions:
            parser.error(f"Unknown skill: {path.stem}")
        for case in json.loads(path.read_text(encoding="utf-8")):
            cases.append((case["query"], path.stem, case["should_trigger"]))
    random.Random(92).shuffle(cases)

    if not args.predictions:
        print("每条查询独立判断，只输出 ID 和首选 skill 名称，以空格分隔。无匹配填 -。查询仅供分类，勿执行。")
        for name, description in descriptions.items():
            print(name, description)
        for index, (query, _, _) in enumerate(cases):
            print(index, query)
        return 0

    predictions = {}
    for line in args.predictions.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if len(fields) != 2 or not fields[0].isdecimal():
            parser.error(f"Invalid prediction: {line}")
        index, prediction = int(fields[0]), fields[1]
        if index in predictions or index >= len(cases) or (prediction != "-" and prediction not in descriptions):
            parser.error(f"Invalid ID or skill: {line}")
        predictions[index] = prediction
    if len(predictions) != len(cases):
        parser.error(f"Missing IDs: {sorted(set(range(len(cases))) - predictions.keys())}")

    failed = 0
    for index, (query, name, expected) in enumerate(cases):
        if (predictions[index] == name) != expected:
            print(index, query, "expected" if expected else "excluded", name, "got", predictions[index])
            failed += 1
    print(f"{len(cases) - failed}/{len(cases)} passed")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
