#!/usr/bin/env python3
"""用标准库检查 SVG/PNG 文件及指定的交付要求。"""

from __future__ import annotations

import argparse
import json
import re
import struct
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CATEGORIES = ("raw_", "process_", "result_")


def _png_metadata(path: Path) -> dict:
    width = height = None
    dpi_x = dpi_y = None
    image_data = False
    with path.open("rb") as stream:
        if stream.read(8) != PNG_SIGNATURE:
            raise ValueError("不是有效的 PNG 文件")
        while True:
            header = stream.read(8)
            if len(header) != 8:
                raise ValueError("PNG 文件截断")
            length, chunk_type = struct.unpack(">I4s", header)
            data = stream.read(length)
            checksum = stream.read(4)
            if len(data) != length or checksum != struct.pack(">I", zlib.crc32(data, zlib.crc32(chunk_type))):
                raise ValueError("PNG 数据块损坏")
            if chunk_type == b"IHDR" and length == 13:
                width, height = struct.unpack(">II", data[:8])
            elif chunk_type == b"pHYs" and length == 9:
                pixels_x, pixels_y, unit = struct.unpack(">IIB", data)
                if unit == 1:
                    dpi_x = pixels_x * 0.0254
                    dpi_y = pixels_y * 0.0254
            elif chunk_type == b"IDAT" and length:
                image_data = True
            elif chunk_type == b"IEND":
                break
    if not width or not height or not image_data:
        raise ValueError("PNG 缺少有效尺寸或图像数据")
    metadata = {"width_px": width, "height_px": height, "dpi_x": dpi_x, "dpi_y": dpi_y}
    if dpi_x and dpi_y:
        metadata["width_in"] = width / dpi_x
        metadata["height_in"] = height / dpi_y
    return metadata


def _svg_metadata(path: Path) -> dict:
    root = ET.parse(path).getroot()
    if root.tag.rsplit("}", 1)[-1] != "svg":
        raise ValueError("根元素不是 svg")
    if not len(root):
        raise ValueError("SVG 中没有图形元素")
    text_count = sum(element.tag.rsplit("}", 1)[-1] == "text" for element in root.iter())
    embedded_raster = any(
        element.tag.rsplit("}", 1)[-1] == "image"
        and "base64" in " ".join(element.attrib.values()).lower()
        for element in root.iter()
    )
    return {"text_count": text_count, "embedded_raster": embedded_raster}


def audit_figure_directory(
    figures_dir: str | Path,
    *,
    min_dpi: int | None = None,
    require_pair: bool = False,
    require_categories: bool = False,
    min_per_category: int | None = None,
    questions: tuple[str, ...] = (),
) -> dict:
    if any(value is not None and value < 1 for value in (min_dpi, min_per_category)):
        raise ValueError("最低 DPI 与每类最低数量必须为正数")
    normalized_questions = tuple(dict.fromkeys(question.strip().casefold() for question in questions))
    if any(not re.fullmatch(r"q[1-9]\d*", question) for question in normalized_questions):
        raise ValueError("子问题标识必须使用 q1、q2 等格式")
    directory = Path(figures_dir).expanduser().resolve()
    issues: list[dict[str, str]] = []
    files: dict[str, dict] = {}
    by_stem: dict[str, set[str]] = {}

    def issue(message: str, severity: str = "ERROR") -> None:
        issues.append({"severity": severity, "message": message})

    candidates = sorted(directory.iterdir()) if directory.is_dir() else ()
    for path in candidates:
        suffix = path.suffix.lower()
        if not path.is_file() or suffix not in {".svg", ".png"} or path.stem.endswith("_grayscale"):
            continue
        try:
            metadata = _png_metadata(path) if suffix == ".png" else _svg_metadata(path)
        except (OSError, ValueError, ET.ParseError, LookupError) as exc:
            issue(f"无法解析 {path.name}：{exc}")
            continue
        files[path.name] = metadata
        by_stem.setdefault(path.stem, set()).add(suffix)
        if suffix == ".png":
            severity = "ERROR" if min_dpi is not None else "WARN"
            threshold = min_dpi or 300
            if not metadata["dpi_x"] or not metadata["dpi_y"]:
                issue(f"{path.name} 缺少 DPI 元数据", severity)
            elif min(metadata["dpi_x"], metadata["dpi_y"]) + 0.5 < threshold:
                issue(f"{path.name} 低于 {threshold} DPI", severity)
        else:
            if not metadata["text_count"]:
                issue(f"{path.name} 没有可编辑文本节点", "WARN")
            if metadata["embedded_raster"]:
                issue(f"{path.name} 含嵌入位图", "WARN")

    if not by_stem and not issues:
        issue("未找到 SVG 或 PNG 原图" if directory.is_dir() else "figures 目录不存在")
    if require_pair:
        for stem, suffixes in by_stem.items():
            missing = {".svg", ".png"} - suffixes
            if missing:
                issue(f"{stem} 缺少配对格式：{', '.join(sorted(missing))}")

    categories = CATEGORIES if require_categories or min_per_category is not None else ()
    minimum = min_per_category or 1
    for prefix in categories:
        count = sum(stem.startswith(prefix) for stem in by_stem)
        if count < minimum:
            issue(f"{prefix} 类仅 {count} 张，低于要求的 {minimum} 张")
    for question in normalized_questions:
        for prefix in categories or ("",):
            start = f"^{prefix}" if prefix else "(?:^|_)"
            pattern = re.compile(rf"{start}{question}(?:_|$)", re.I)
            if not any(pattern.search(stem) for stem in by_stem):
                issue(f"子问题 {question} 缺少 {prefix}图")

    return {
        "ok": not any(item["severity"] == "ERROR" for item in issues),
        "directory": str(directory),
        "questions": list(normalized_questions),
        "files": files,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figures_dir", help="待检目录，忽略子目录和 *_grayscale 预览")
    parser.add_argument("--min-dpi", type=int, help="要求每张 PNG 达到指定 DPI")
    parser.add_argument("--require-pair", action="store_true", help="要求同名 SVG 和 PNG 成对")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--min-per-category", type=int, help="要求 raw_、process_、result_ 各至少 N 张")
    group.add_argument("--no-category-check", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--questions", nargs="+", default=(), metavar="Q",
                        help="按文件名检查 q1、q2 等，指定分类时逐类检查")
    parser.add_argument("--strict", action="store_true", help="存在 ERROR 时返回非零退出码")
    args = parser.parse_args()
    try:
        report = audit_figure_directory(
            args.figures_dir,
            min_dpi=args.min_dpi,
            require_pair=args.require_pair,
            min_per_category=args.min_per_category,
            questions=tuple(args.questions),
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if args.strict and not report["ok"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
