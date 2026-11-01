#!/usr/bin/env python3
"""Non-destructive QA inventory and contact sheets for the IncuBrix Option 2 project."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    print("ERROR: Pillow is required. Install with: python -m pip install Pillow")
    raise SystemExit(2)

ROOT = Path.cwd()
PLAN_PATH = ROOT / "data" / "content_plan.json"
ASSET_ROOT = ROOT / "outputs" / "assets"
QA_ROOT = ROOT / "outputs" / "qa"


def load_font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def make_sheet(items: list[tuple[str, Path]], destination: Path, *, cols: int, cell_w: int, cell_h: int) -> None:
    if not items:
        return
    rows = (len(items) + cols - 1) // cols
    pad = 16
    canvas = Image.new("RGB", (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad), "white")
    draw = ImageDraw.Draw(canvas)
    font = load_font(15)
    for index, (label, path) in enumerate(items):
        x = pad + (index % cols) * cell_w
        y = pad + (index // cols) * cell_h
        draw.text((x, y), label, fill="black", font=font)
        try:
            with Image.open(path) as source:
                thumb = ImageOps.contain(source.convert("RGB"), (cell_w - 12, cell_h - 42))
            px = x + (cell_w - thumb.width) // 2
            py = y + 25 + (cell_h - 42 - thumb.height) // 2
            canvas.paste(thumb, (px, py))
            draw.rectangle((x, y + 24, x + cell_w - 1, y + cell_h - 1), outline="#999999")
        except Exception as exc:
            draw.text((x + 8, y + 45), f"IMAGE ERROR: {exc}", fill="red", font=font)
    canvas.save(destination, quality=90)


def ffmpeg_path() -> str | None:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def video_duration(ffmpeg: str, path: Path) -> str:
    # ffmpeg prints stream metadata to stderr even when no output is requested.
    proc = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path), "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace"
    )
    text = proc.stderr
    match = re.search(r"Duration:\s*(\d{2}:\d{2}:\d{2}(?:\.\d+)?)", text)
    return match.group(1) if match else "UNKNOWN"


def main() -> int:
    if not PLAN_PATH.exists():
        print(f"ERROR: Cannot find {PLAN_PATH.relative_to(ROOT)}. Run from the project root.")
        return 2
    try:
        plan: dict[str, Any] = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
        assets = plan["assets"]
    except Exception as exc:
        print(f"ERROR: Could not read content plan: {exc}")
        return 2

    QA_ROOT.mkdir(parents=True, exist_ok=True)
    frame_root = QA_ROOT / "video_frames"
    frame_root.mkdir(parents=True, exist_ok=True)
    ffmpeg = ffmpeg_path()
    required_fields = ["platform", "format", "content_pillar", "hook", "caption", "cta", "hashtags", "source_claims", "scheduled_date"]
    rows: list[dict[str, str]] = []
    static_items: list[tuple[str, Path]] = []
    video_items: list[tuple[str, Path]] = []
    missing: list[str] = []
    field_issues: list[str] = []
    video_meta: list[str] = []
    rights_pending = 0

    for asset in assets:
        aid = str(asset.get("asset_id", "UNKNOWN"))
        fmt = asset.get("format", "")
        folder = ASSET_ROOT / aid
        if fmt == "Short video":
            expected = [folder / f"{aid}.mp4"]
        elif fmt == "Carousel":
            slide_count = len(asset.get("slides", []))
            expected = [folder / f"{aid}_slide_{i:02d}.png" for i in range(1, slide_count + 1)]
            expected.append(folder / "SLIDES.txt")
        elif fmt == "Graphic":
            expected = [folder / f"{aid}.png"]
        elif fmt == "Text post":
            expected = [folder / f"{aid}.txt"]
        else:
            expected = []
            field_issues.append(f"{aid}: unrecognised format {fmt!r}")

        absent = [p for p in expected if not p.exists()]
        if absent:
            missing.extend(str(p.relative_to(ROOT)) for p in absent)

        absent_fields = [key for key in required_fields if key not in asset or asset.get(key) in (None, "", [])]
        if absent_fields:
            field_issues.append(f"{aid}: missing/empty fields: {', '.join(absent_fields)}")
        if asset.get("rights_checked") is not True:
            rights_pending += 1

        for p in expected:
            if not p.exists() or p.suffix.lower() not in {".png", ".mp4", ".txt"}:
                continue
            status = "PRESENT"
            dimensions = ""
            duration = ""
            if p.suffix.lower() == ".png":
                try:
                    with Image.open(p) as im:
                        dimensions = f"{im.width}x{im.height}"
                    static_items.append((f"{aid} | {p.name}", p))
                except Exception as exc:
                    status = f"IMAGE_ERROR: {exc}"
            elif p.suffix.lower() == ".mp4":
                if ffmpeg:
                    duration = video_duration(ffmpeg, p)
                    frame = frame_root / f"{aid}_frame.jpg"
                    proc = subprocess.run(
                        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-ss", "1", "-i", str(p), "-frames:v", "1", str(frame)],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace"
                    )
                    if proc.returncode == 0 and frame.exists():
                        try:
                            with Image.open(frame) as im:
                                dimensions = f"{im.width}x{im.height}"
                            video_items.append((f"{aid} | {duration}s", frame))
                        except Exception as exc:
                            status = f"FRAME_ERROR: {exc}"
                    else:
                        status = "FRAME_EXTRACTION_FAILED"
                else:
                    status = "FFMPEG_NOT_AVAILABLE"
                video_meta.append(f"{aid}: duration={duration or 'NOT_CHECKED'}, frame={dimensions or 'NOT_CHECKED'}, file_bytes={p.stat().st_size}")
            rows.append({
                "asset_id": aid, "platform": str(asset.get("platform", "")), "format": str(fmt),
                "file": str(p.relative_to(ROOT)), "status": status, "dimensions": dimensions,
                "duration": duration, "bytes": str(p.stat().st_size)
            })

    if static_items:
        make_sheet(static_items, QA_ROOT / "static_contact_sheet.jpg", cols=4, cell_w=250, cell_h=315)
    if video_items:
        make_sheet(video_items, QA_ROOT / "video_contact_sheet.jpg", cols=2, cell_w=230, cell_h=430)

    csv_path = QA_ROOT / "inventory.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["asset_id", "platform", "format", "file", "status", "dimensions", "duration", "bytes"])
        writer.writeheader()
        writer.writerows(rows)

    print("INCuBRIX ASSET QA INVENTORY")
    print("ASSET RECORDS:", len(assets))
    print("EXPECTED OUTPUT FILES:", sum(1 for row in rows))
    print("MISSING OUTPUT FILES:", len(missing))
    print("CONTENT FIELD ISSUES:", len(field_issues))
    print("RIGHTS CHECKS STILL PENDING:", rights_pending, "of", len(assets))
    print("FFMPEG AVAILABLE:", bool(ffmpeg))
    print("INVENTORY:", csv_path.relative_to(ROOT))
    if static_items:
        print("STATIC CONTACT SHEET:", (QA_ROOT / "static_contact_sheet.jpg").relative_to(ROOT))
    if video_items:
        print("VIDEO CONTACT SHEET:", (QA_ROOT / "video_contact_sheet.jpg").relative_to(ROOT))
    if missing:
        print("\nMISSING FILES:")
        for item in missing:
            print(" -", item)
    if field_issues:
        print("\nCONTENT FIELD ISSUES:")
        for item in field_issues:
            print(" -", item)
    if video_meta:
        print("\nVIDEO DETAILS:")
        for item in video_meta:
            print(" -", item)
    print("\nIMPORTANT: This is structural/media QA only. It does NOT approve claims, rights, brand fit, platform-native quality or publication readiness.")
    return 0 if not missing and not field_issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
