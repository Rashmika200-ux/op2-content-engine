"""Low-memory branded renderer for IncuBrix Option 2 assets.

Video output is a 9:16, caption-led silent prototype. Add a reviewed,
rights-cleared voiceover/music track in a later production pass.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

# IncuBrix-inspired working palette. Verify against official brand guidelines.
NAVY = (16, 36, 58)
TEAL = (39, 215, 197)
BLUE = (71, 121, 168)
PALE = (245, 248, 251)
WHITE = (255, 255, 255)
MUTED = (82, 101, 122)
LIGHT = (220, 231, 240)
DARK = (9, 22, 37)


def _font(size: int, bold: bool = False):
    candidates: list[str] = []
    if os.name == "nt":
        candidates += [
            r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    words = str(text).split()
    if not words:
        return []
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), trial, font=font)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _fit_font(draw: ImageDraw.ImageDraw, text: str, start: int, min_size: int,
              max_width: int, max_lines: int, bold: bool = True):
    for size in range(start, min_size - 1, -2):
        font = _font(size, bold)
        lines = _wrap(draw, text, font, max_width)
        if len(lines) <= max_lines:
            return font, lines
    font = _font(min_size, bold)
    return font, _wrap(draw, text, font, max_width)[:max_lines]



def _draw_panel(size: tuple[int, int], title: str, body: str,
                label: str = "CREATOR WORKFLOW") -> Image.Image:
    """Render a social card with measured title/body zones and a protected footer."""
    w, h = size
    im = Image.new("RGB", size, PALE)
    d = ImageDraw.Draw(im)

    margin = int(w * 0.065)
    inner_x = margin + int(w * 0.055)
    inner_w = w - 2 * inner_x

    radius = max(18, int(w * 0.035))
    d.rounded_rectangle(
        (margin, margin, w - margin, h - margin),
        radius=radius, fill=WHITE, outline=LIGHT,
        width=max(2, w // 360)
    )

    # Header
    header_h = int(h * 0.115)
    d.rounded_rectangle(
        (margin, margin, w - margin, margin + header_h),
        radius=radius, fill=NAVY
    )

    label_text = str(label).upper()[:56]
    label_size = max(14, int(w * 0.020))
    label_font = _font(label_size, True)
    label_max_width = w - 2 * (margin + int(w * 0.045))

    while label_size > 12 and d.textbbox(
        (0, 0), label_text, font=label_font
    )[2] > label_max_width:
        label_size -= 1
        label_font = _font(label_size, True)

    label_bbox = d.textbbox((0, 0), label_text, font=label_font)
    label_y = margin + (header_h - (label_bbox[3] - label_bbox[1])) // 2
    d.text(
        (margin + int(w * 0.045), label_y),
        label_text, font=label_font, fill=TEAL
    )

    # Reserve footer space before positioning any content.
    footer_h = int(h * 0.105)
    footer_bottom = h - margin - int(h * 0.045)
    footer_top = footer_bottom - footer_h
    content_top = margin + header_h + int(h * 0.085)
    content_bottom = footer_top - int(h * 0.055)

    # Fit title into a bounded title region.
    title_start = max(28, int(w * 0.061))
    title_min = max(23, int(w * 0.034))
    title_max_height = int(h * 0.28)

    chosen_title = None
    for size_px in range(title_start, title_min - 1, -1):
        font = _font(size_px, True)
        lines = _wrap(d, title, font, inner_w)
        line_h = max(size_px + 8, int(size_px * 1.30))
        if len(lines) <= 3 and len(lines) * line_h <= title_max_height:
            chosen_title = (font, lines, line_h)
            break

    if chosen_title is None:
        font = _font(title_min, True)
        lines = _wrap(d, title, font, inner_w)[:3]
        line_h = max(title_min + 8, int(title_min * 1.30))
        chosen_title = (font, lines, line_h)

    title_font, title_lines, title_line_h = chosen_title
    title_y = content_top

    for line in title_lines:
        d.text((inner_x, title_y), line, font=title_font, fill=NAVY)
        title_y += title_line_h

    # Measure available body space after the title.
    body_y = title_y + int(h * 0.035)
    available_h = max(0, content_bottom - body_y)

    body_start = max(18, int(w * 0.027))
    body_min = max(16, int(w * 0.018))

    chosen_body = None
    for size_px in range(body_start, body_min - 1, -1):
        font = _font(size_px, False)
        lines = _wrap(d, body, font, inner_w)
        line_h = max(size_px + 8, int(size_px * 1.55))
        if len(lines) * line_h <= available_h:
            chosen_body = (font, lines, line_h)
            break

    if chosen_body is None:
        font = _font(body_min, False)
        lines = _wrap(d, body, font, inner_w)
        line_h = max(body_min + 8, int(body_min * 1.55))
        max_lines = max(0, available_h // line_h)
        lines = lines[:max_lines]

        # Add a visible truncation marker without exceeding the text width.
        if lines and len(_wrap(d, body, font, inner_w)) > max_lines:
            last = lines[-1].rstrip(" .")
            while last and d.textbbox(
                (0, 0), last + "?", font=font
            )[2] > inner_w:
                last = last[:-1]
            lines[-1] = last + "?"

        chosen_body = (font, lines, line_h)

    body_font, body_lines, body_line_h = chosen_body

    # Draw only inside the measured content region.
    for line in body_lines:
        bbox = d.textbbox((inner_x, body_y), line, font=body_font)
        if bbox[3] > content_bottom:
            break
        d.text((inner_x, body_y), line, font=body_font, fill=MUTED)
        body_y += body_line_h

    # Footer is drawn last and never overlaps the body region.
    footer = (inner_x, footer_top, w - inner_x, footer_bottom)
    d.rounded_rectangle(
        footer, radius=max(12, int(w * 0.018)), fill=TEAL
    )

    footer_text = "Create once. Adapt with purpose."
    footer_font = _font(max(14, int(w * 0.018)), True)
    footer_bbox = d.textbbox((0, 0), footer_text, font=footer_font)
    footer_text_h = footer_bbox[3] - footer_bbox[1]
    footer_text_y = footer_top + (footer_h - footer_text_h) // 2

    d.text(
        (footer[0] + int(w * 0.025), footer_text_y),
        footer_text, font=footer_font, fill=NAVY
    )

    return im


def _make_video_scene(asset: dict[str, Any], scene: dict[str, Any],
                      scene_index: int, scene_count: int,
                      size: tuple[int, int]) -> Image.Image:
    """Create a distinct scene composition for a vertical, caption-led video."""
    w, h = size
    im = Image.new("RGB", size, DARK)
    d = ImageDraw.Draw(im)

    # Background geometry adds motion-friendly visual interest without stock media.
    d.ellipse((int(w * .60), -int(h * .10), int(w * 1.18), int(h * .25)), fill=(20, 51, 73))
    d.ellipse((-int(w * .24), int(h * .73), int(w * .40), int(h * 1.10)), fill=(18, 48, 65))

    pad = int(w * .075)
    # Progress / identity header.
    d.rounded_rectangle((pad, int(h * .055), w - pad, int(h * .14)),
                        radius=24, fill=NAVY, outline=(43, 74, 98), width=2)
    label = str(asset.get("content_pillar", "CREATOR WORKFLOW")).upper()[:34]
    d.text((pad + 22, int(h * .085)), label, font=_font(17, True), fill=TEAL)
    d.text((w - pad - 76, int(h * .085)), f"{scene_index + 1:02d}/{scene_count:02d}",
           font=_font(16, True), fill=WHITE)

    # Large editorial card.
    card_top, card_bottom = int(h * .205), int(h * .79)
    d.rounded_rectangle((pad, card_top, w - pad, card_bottom),
                        radius=30, fill=WHITE)
    accent_x = pad + 28
    accent_y = card_top + 36
    d.rounded_rectangle((accent_x, accent_y, accent_x + 66, accent_y + 9),
                        radius=5, fill=TEAL)

    title = str(scene.get("on_screen_text") or asset.get("hook", "A useful idea"))
    max_title_w = w - 2 * pad - 56
    title_font, title_lines = _fit_font(d, title, 47, 31, max_title_w, 4, True)
    y = card_top + int(h * .13)
    for line in title_lines:
        d.text((pad + 28, y), line, font=title_font, fill=NAVY)
        y += int(title_font.size * 1.32)

    # Narration is rendered as readable on-screen copy. No synthetic voice or music.
    narration = str(scene.get("narration", ""))
    body_font = _font(25, False)
    body_lines = _wrap(d, narration, body_font, max_title_w)
    body_y = y + 28
    available_h = card_bottom - int(h * .08) - body_y
    line_h = 44
    max_lines = max(1, available_h // line_h)
    if len(body_lines) > max_lines:
        body_lines = body_lines[:max_lines]
        body_lines[-1] = body_lines[-1].rstrip(" .") + "…"
    for line in body_lines:
        d.text((pad + 28, body_y), line, font=body_font, fill=MUTED)
        body_y += line_h

    # CTA / subtitle footer remains clear of the platform playback controls.
    footer_y = int(h * .835)
    d.text((pad + 8, footer_y), "ONE SOURCE  ·  MANY USEFUL IDEAS",
           font=_font(17, True), fill=TEAL)
    d.text((pad + 8, footer_y + 42), "Save this workflow for your next recording.",
           font=_font(19, False), fill=WHITE)
    return im


def _write_video(asset: dict[str, Any], folder: Path) -> Path:
    """Render a 20-second 9:16 silent prototype in a low-memory frame stream."""
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    path = folder / f"{asset['asset_id']}.mp4"
    width, height, fps, seconds = 720, 1280, 24, 20
    scenes = asset.get("video_script") or [
        {"on_screen_text": asset.get("hook", "One useful idea"),
         "narration": asset.get("caption", "")}
    ]
    scene_count = len(scenes)
    if not scene_count:
        raise ValueError(f"{asset.get('asset_id', 'video')}: no video_script scenes")

    command = [
        ffmpeg, "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-", "-an", "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    frames_per_scene = fps * seconds // scene_count
    fade_frames = max(1, int(fps * 0.30))
    previous: Image.Image | None = None
    try:
        for index, scene in enumerate(scenes):
            current = _make_video_scene(asset, scene, index, scene_count, (width, height))
            for local_frame in range(frames_per_scene):
                frame = current
                if previous is not None and local_frame < fade_frames:
                    alpha = (local_frame + 1) / fade_frames
                    frame = Image.blend(previous, current, alpha)
                # Smooth progress indicator along the bottom edge.
                frame = frame.copy()
                draw = ImageDraw.Draw(frame)
                x0, x1 = 48, width - 48
                y0, y1 = height - 28, height - 18
                draw.rounded_rectangle((x0, y0, x1, y1), radius=5, fill=(65, 83, 100))
                progress = (index * frames_per_scene + local_frame + 1) / (fps * seconds)
                draw.rounded_rectangle((x0, y0, x0 + int((x1 - x0) * progress), y1),
                                       radius=5, fill=TEAL)
                if proc.stdin is None:
                    raise RuntimeError("FFmpeg input pipe is unavailable")
                proc.stdin.write(frame.tobytes())
            previous = current
    except Exception:
        proc.kill()
        raise
    finally:
        if proc.stdin:
            proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    code = proc.wait()
    if code != 0:
        raise RuntimeError(f"FFmpeg failed for {path.name}: {stderr[-1500:]}")
    return path


def render_asset(asset: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    fmt = asset["format"]
    if fmt == "Short video":
        return _write_video(asset, out_dir)
    if fmt == "Text post":
        path = out_dir / f"{asset['asset_id']}.txt"
        path.write_text(
            f"{asset['hook']}\n\n{asset['caption']}\n\n{asset['cta']}\n"
            f"{' '.join(asset.get('hashtags', []))}\n", encoding="utf-8")
        return path
    if fmt == "Carousel":
        slides = asset.get("slides", [])
        if len(slides) < 3:
            raise ValueError(f"{asset['asset_id']}: carousel needs at least 3 slides")
        for i, slide in enumerate(slides, start=1):
            image = _draw_panel((1080, 1350), slide.get("title", ""),
                                slide.get("body", ""),
                                label=f"{asset.get('content_pillar', 'CREATOR TIPS')} · {i}/{len(slides)}")
            image.save(out_dir / f"{asset['asset_id']}_slide_{i:02d}.png", optimize=True)
        manifest = out_dir / "SLIDES.txt"
        manifest.write_text("Carousel slide order:\n" + "\n".join(
            f"{asset['asset_id']}_slide_{i:02d}.png" for i in range(1, len(slides) + 1)), encoding="utf-8")
        return manifest
    if fmt == "Graphic":
        image = _draw_panel((1080, 1350), asset.get("hook", ""),
                            asset.get("caption", ""),
                            label=asset.get("content_pillar", "CREATOR WORKFLOW"))
        path = out_dir / f"{asset['asset_id']}.png"
        image.save(path, optimize=True)
        return path
    raise ValueError(f"Unsupported format: {fmt}")
