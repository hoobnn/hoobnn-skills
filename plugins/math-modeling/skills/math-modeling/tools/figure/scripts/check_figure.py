"""
scipilot-figure-skill :: check_figure.py
========================================
Pre-submission figure compliance audit.

逐文件检查格式、像素尺寸/DPI、PDF 字体嵌入。明确指定的位图尺寸与 DPI
作为要求，其他出版建议只提示。
非破坏性——只读、不修改原图。

Usage
-----
    from check_figure import check_figure, print_report
    issues, info = check_figure("figs/fig1.pdf", min_dpi=300, target_inches=(3.5, 2.625))
    print_report("figs/fig1.pdf", issues, info)

CLI:
    python check_figure.py figs/fig1.pdf figs/fig2.png --min-dpi 300
    python check_figure.py figs/*.pdf --strict   # 任意 FAIL 即 exit 2
"""
from __future__ import annotations

import argparse
import glob
import math
import os
import sys
import xml.etree.ElementTree as ET
from typing import Any

JPEG_FORMATS = {"jpg", "jpeg"}
VECTOR_FORMATS = {"pdf", "svg", "eps"}
RASTER_OK_FORMATS = {"png", "tiff", "tif"}

# Severity 序号越高越严重
SEVERITY = {"INFO": 0, "WARN": 1, "FAIL": 2}


def _ext(path: str) -> str:
    return os.path.splitext(path)[1].lower().lstrip(".")


def _check_raster(path: str, ext: str, min_dpi: int | None,
                  target_inches: tuple[float, float] | None) -> tuple[list, dict]:
    """位图（PNG/TIFF/JPEG）合规性检查。"""
    issues: list[tuple[str, str]] = []
    info: dict[str, Any] = {"category": "raster", "ext": ext}

    if ext in JPEG_FORMATS:
        issues.append(("WARN",
                       "JPEG 不适合线条/文字类数据图（有损压缩）。"
                       "改用 PDF/SVG（矢量）或 PNG/TIFF（位图）。"))

    required = min_dpi is not None or target_inches is not None
    try:
        from PIL import Image
    except ImportError:
        issues.append(("FAIL" if required else "INFO",
                       "Pillow 未安装，跳过像素/DPI 检查："
                       "pip install Pillow 后可启用。"))
        return issues, info

    try:
        with Image.open(path) as img:
            info["size_px"] = img.size
            dpi = img.info.get("dpi")
            info["dpi"] = dpi
            img.verify()
    except Exception as e:
        issues.append(("FAIL", f"无法读取图像：{e}"))
        return issues, info

    if dpi is None:
        issues.append(("FAIL" if required else "WARN", "缺少 DPI 元数据，无法验证印刷尺寸。"))
        return issues, info
    dx, dy = dpi if isinstance(dpi, tuple) else (dpi, dpi)
    if not all(math.isfinite(x) and x > 0 for x in (dx, dy)):
        issues.append(("FAIL", f"无效的 DPI 元数据：{dpi}"))
        return issues, info
    # PNG 的像素/米换算可能把 300 DPI 存为 299.9994。
    actual = round(min(dx, dy))
    if min_dpi is not None and actual < min_dpi:
        issues.append(("FAIL", f"DPI = {actual} 低于要求的 {min_dpi}。"))
    elif min_dpi is None and actual < 300:
        issues.append(("WARN", f"DPI = {actual}，印刷时建议至少 300 DPI。"))
    if target_inches is not None:
        tw, th = target_inches
        width, height = info["size_px"][0] / dx, info["size_px"][1] / dy
        if abs(width - tw) > 0.1 or abs(height - th) > 0.1:
            issues.append(("FAIL", f"实际尺寸约 {width:.2f}×{height:.2f} in，目标 {tw}×{th} in。"))
    return issues, info


def _check_pdf_fonts(path: str) -> list[tuple[str, str]]:
    """检查 PDF 的字体嵌入类型——多家期刊拒收 Type 3 (CFF outlines)。"""
    issues: list[tuple[str, str]] = []
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader  # noqa: F401
        except ImportError:
            issues.append(("INFO",
                           "pypdf / PyPDF2 未安装，跳过字体嵌入类型检查。"
                           "pip install pypdf 后可启用。"))
            return issues

    try:
        reader = PdfReader(path)
        pages = list(reader.pages)
        if not pages:
            return [("FAIL", "PDF 没有页面")]
    except Exception as e:
        issues.append(("FAIL", f"PDF 无法解析以检查字体：{e}"))
        return issues

    bad_fonts: list[str] = []
    not_embedded: list[str] = []
    for page in pages:
        try:
            resources = page.get("/Resources")
            if not resources:
                continue
            fonts = resources.get("/Font")
            if not fonts:
                continue
            for fobj in fonts.get_object().values():
                font = fobj.get_object()
                # Matplotlib 的 Type 0 字体把嵌入信息放在 CID 子字体。
                if font.get("/DescendantFonts"):
                    font = font["/DescendantFonts"][0].get_object()
                subtype = str(font.get("/Subtype", ""))
                base = str(font.get("/BaseFont", "?"))
                descriptor = font.get("/FontDescriptor")
                if descriptor:
                    descriptor = descriptor.get_object()
                    embedded = any(k in descriptor for k in
                                   ("/FontFile", "/FontFile2", "/FontFile3"))
                else:
                    embedded = False
                if "Type3" in subtype:
                    bad_fonts.append(f"{base} ({subtype})")
                elif not embedded and "Type1" not in subtype:
                    not_embedded.append(base)
        except Exception as exc:
            issues.append(("WARN", f"未能完整检查 PDF 字体：{exc}"))
    if bad_fonts:
        issues.append((
            "WARN",
            f"PDF 中含 Type 3 字体: {', '.join(set(bad_fonts))[:200]}. "
            "Type 3 字体放大后会糊，多家期刊拒收。"
            "在 matplotlib 中设 rcParams['pdf.fonttype'] = 42 重出图。"
        ))
    if not_embedded:
        issues.append((
            "WARN",
            f"PDF 中以下字体可能未嵌入: {', '.join(set(not_embedded))[:200]}. "
            "导致他人电脑打开变成替代字体。"
        ))
    return issues


def _check_svg(path: str) -> list[tuple[str, str]]:
    """SVG 简检：警告 base64 嵌入的位图（破坏矢量优势）。"""
    issues: list[tuple[str, str]] = []
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError, ValueError, LookupError) as e:
        return [("FAIL", f"SVG 无法解析: {e}")]
    if root.tag.rsplit("}", 1)[-1] != "svg":
        return [("FAIL", "文件根元素不是 SVG")]
    if not len(root):
        return [("FAIL", "SVG 中没有图形元素")]
    if any(v.startswith("data:image/") for el in root.iter() for v in el.attrib.values()):
        issues.append(("WARN",
                       "SVG 中包含 base64 嵌入的位图——会丢失矢量优势。"
                       "检查是否在 plot 中误用了 imshow 或图像贴图。"))
    return issues


def check_figure(path: str, min_dpi: int | None = None,
                 target_inches: tuple[float, float] | None = None
                 ) -> tuple[list[tuple[str, str]], dict]:
    """
    审计一张图。返回 (issues, info)。
    issues: [(severity, message), ...]; severity ∈ {INFO, WARN, FAIL}
    info: 元数据字典（格式、像素、DPI 等）
    """
    issues: list[tuple[str, str]] = []
    info: dict[str, Any] = {"path": path}

    if not os.path.isfile(path) or not os.path.getsize(path):
        return [("FAIL", f"没有可检查的非空图文件: {path}")], info

    ext = _ext(path)
    info["ext"] = ext
    info["size_bytes"] = os.path.getsize(path)

    if ext in VECTOR_FORMATS:
        info["category"] = "vector"
        if ext == "pdf":
            issues.extend(_check_pdf_fonts(path))
        elif ext == "svg":
            issues.extend(_check_svg(path))
    elif ext in RASTER_OK_FORMATS or ext in JPEG_FORMATS:
        sub_issues, sub_info = _check_raster(path, ext, min_dpi, target_inches)
        issues.extend(sub_issues)
        info.update(sub_info)
    else:
        issues.append(("FAIL", f"不支持的扩展名: .{ext}"))

    return issues, info


def print_report(path: str, issues: list, info: dict) -> str:
    """以可读格式打印一张图的审计结果，返回 overall verdict 字符串。"""
    print(f"\n--- {path} ---")
    if "category" in info:
        print(f"  category: {info['category']}  ext: {info['ext']}  "
              f"size: {info.get('size_bytes', '?')} B")
    if info.get("size_px"):
        print(f"  pixels: {info['size_px'][0]}x{info['size_px'][1]}  "
              f"dpi: {info.get('dpi')}")

    if not issues:
        print("  [PASS] 无问题。")
        return "PASS"

    max_sev = max(SEVERITY[s] for s, _ in issues)
    verdict = {2: "FAIL", 1: "WARN", 0: "INFO"}[max_sev]
    for severity, msg in sorted(issues, key=lambda x: -SEVERITY[x[0]]):
        print(f"  [{severity}] {msg}")
    print(f"  >>> verdict: {verdict}")
    return verdict


def _cli() -> int:
    p = argparse.ArgumentParser(description="scipilot-figure-skill compliance checker")
    p.add_argument("paths", nargs="+", help="图文件、包含图文件的目录或 glob")
    p.add_argument("--min-dpi", type=int, help="位图最低 DPI，未指定时仅给建议")
    p.add_argument("--width-in", type=float, help="目标宽度(英寸)")
    p.add_argument("--height-in", type=float, help="目标高度(英寸)")
    p.add_argument("--strict", action="store_true",
                   help="任意 FAIL 即 exit code 2")
    args = p.parse_args()

    target = None
    if args.min_dpi is not None and args.min_dpi <= 0:
        p.error("--min-dpi 必须为正")
    if args.width_in is not None or args.height_in is not None:
        if not all(v is not None and math.isfinite(v) and v > 0 for v in (args.width_in, args.height_in)):
            p.error("请同时指定正数 --width-in 和 --height-in")
        target = (args.width_in, args.height_in)

    expanded: list[str] = []
    for pat in args.paths:
        for path in glob.glob(pat) or [pat]:
            if os.path.isdir(path):
                images = sorted(os.path.join(path, f) for f in os.listdir(path)
                                if _ext(f) in VECTOR_FORMATS | RASTER_OK_FORMATS | JPEG_FORMATS
                                and not f.endswith("_grayscale.png"))
                expanded.extend(images or [path])
            else:
                expanded.append(path)

    any_fail = False
    for path in expanded:
        issues, info = check_figure(path, min_dpi=args.min_dpi, target_inches=target)
        verdict = print_report(path, issues, info)
        if verdict == "FAIL":
            any_fail = True

    print()
    if args.strict and any_fail:
        print("[scipilot-figure-skill] strict mode: at least one FAIL — exit 2")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
