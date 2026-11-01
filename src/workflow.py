from __future__ import annotations
import csv, json, re, textwrap
from pathlib import Path
from datetime import date, timedelta
from typing import Any

REQUIRED_FIELDS = ["asset_id", "platform", "format", "content_pillar", "hook", "caption", "cta", "hashtags", "slides", "rights_checked"]
ALLOWED_PLATFORMS = {"Instagram", "YouTube Shorts", "LinkedIn"}
ALLOWED_FORMATS = {"Short video", "Carousel", "Graphic", "Text post"}


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def prepare(root: Path) -> Path:
    source = (root / "data" / "source_input.md").read_text(encoding="utf-8").strip()
    brand = _read_json(root / "data" / "brand_profile.json")
    prompt = f'''You are preparing a social content batch for {brand['brand']}.
Use ONLY facts supported by the source input and the approved public capabilities below. Do not invent metrics, customer results, testimonials, product features, or availability.

BRAND VOICE: {', '.join(brand['voice'])}
AUDIENCE: {', '.join(brand['audience'])}
PUBLICLY DESCRIBED CAPABILITIES: {', '.join(brand['publicly_described_capabilities'])}
COMING SOON / DO NOT CLAIM AS AVAILABLE: {', '.join(brand['publicly_marked_coming_soon'])}

SOURCE INPUT:
{source}

Create exactly 30 platform-specific assets as valid JSON only, with top-level key "assets". Use 10 Short video assets (60 seconds or less), 5 Carousel assets, 5 Graphic assets, and 10 Text post assets. Cover Instagram, YouTube Shorts and LinkedIn. Include these fields on every asset: asset_id, platform, format, content_pillar, hook, caption, cta, hashtags (array), slides (array of objects with title and body; 3-5 items for a carousel, one item for graphics, empty for video/text), video_script (array of 3-6 short scenes with on_screen_text and narration; required for video, empty otherwise), source_claims (array of claims drawn from source input), rights_checked (boolean; set false until human review), ai_label_needed (boolean; assess platform rules), scheduled_date (YYYY-MM-DD). Keep claims conservative. Do not invent URLs or performance figures. Return no markdown fences.'''
    out = root / "outputs" / "ai_prompt_pack.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(prompt, encoding="utf-8")
    return out


def validate_plan(root: Path) -> tuple[bool, list[str]]:
    path = root / "data" / "content_plan.json"
    if not path.exists():
        return False, ["MISSING: data/content_plan.json. Run `python run.py prepare`, complete the AI drafting step, and save the JSON response there."]
    try:
        data = _read_json(path)
    except Exception as exc:
        return False, [f"JSON ERROR: {exc}"]
    assets = data.get("assets") if isinstance(data, dict) else None
    if not isinstance(assets, list):
        return False, ["SCHEMA ERROR: top-level 'assets' must be a list."]
    messages: list[str] = []
    ids = []
    formats = {f: 0 for f in ALLOWED_FORMATS}
    platforms = set()
    issues = 0
    for i, asset in enumerate(assets, start=1):
        if not isinstance(asset, dict):
            messages.append(f"ROW {i}: asset must be an object.")
            issues += 1
            continue
        missing = [f for f in REQUIRED_FIELDS if f not in asset]
        if missing:
            messages.append(f"ROW {i}: missing fields {', '.join(missing)}")
            issues += 1
            continue
        ids.append(str(asset["asset_id"]))
        platform = asset["platform"]
        fmt = asset["format"]
        if platform not in ALLOWED_PLATFORMS:
            messages.append(f"ROW {i}: unsupported platform {platform!r}")
            issues += 1
        else:
            platforms.add(platform)
        if fmt not in ALLOWED_FORMATS:
            messages.append(f"ROW {i}: unsupported format {fmt!r}")
            issues += 1
        else:
            formats[fmt] += 1
        for f in ["hook", "caption", "cta", "content_pillar"]:
            if not str(asset.get(f, "")).strip():
                messages.append(f"ROW {i}: {f} is blank")
                issues += 1
        if not isinstance(asset.get("rights_checked"), bool):
            messages.append(f"ROW {i}: rights_checked must be true/false")
            issues += 1
        if fmt == "Short video" and not asset.get("video_script"):
            messages.append(f"ROW {i}: video_script required for short video")
            issues += 1
        if fmt == "Carousel" and len(asset.get("slides", [])) < 3:
            messages.append(f"ROW {i}: carousel requires at least 3 slides")
            issues += 1
    if len(ids) != len(set(ids)):
        messages.append("DUPLICATES: asset_id values must be unique.")
        issues += 1
    if len(assets) < 30:
        messages.append(f"COUNT: {len(assets)} assets found; minimum is 30.")
        issues += 1
    if formats["Short video"] < 10:
        messages.append(f"COUNT: {formats['Short video']} short videos; minimum is 10.")
        issues += 1
    if formats["Carousel"] + formats["Graphic"] < 5:
        messages.append("COUNT: minimum 5 carousels or graphics not met.")
        issues += 1
    if len(platforms) < 3:
        messages.append(f"PLATFORMS: {len(platforms)} used; minimum is 3.")
        issues += 1
    if issues == 0:
        messages.append(f"STRUCTURE PASS: {len(assets)} assets; platforms={', '.join(sorted(platforms))}; videos={formats['Short video']}; carousels+graphics={formats['Carousel'] + formats['Graphic']}. Human rights/claim review is still required.")
    return issues == 0, messages


def build_outputs(root: Path) -> str:
    from .render import render_asset
    data = _read_json(root / "data" / "content_plan.json")
    out_dir = root / "outputs" / "assets"
    source_dir = root / "outputs" / "sources"
    out_dir.mkdir(parents=True, exist_ok=True)
    source_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    seen = set()
    for asset in data["assets"]:
        asset_id = re.sub(r"[^A-Za-z0-9_-]", "_", str(asset["asset_id"]))
        signature = re.sub(r"\W+", " ", (asset["hook"] + " " + asset["caption"]).lower()).strip()
        duplicate = signature in seen
        seen.add(signature)
        if duplicate:
            raise ValueError(f"Duplicate content detected for {asset_id}")
        source_path = source_dir / f"{asset_id}.json"
        source_path.write_text(json.dumps(asset, ensure_ascii=False, indent=2), encoding="utf-8")
        final_path = render_asset(asset, out_dir / asset_id)
        platform_slug = asset["platform"].lower().replace(" ", "_")
        utm = f"https://www.incubrix.com/?utm_source={platform_slug}&utm_medium=social&utm_campaign=creator_workflow_30day"
        rows.append({
            "asset_id": asset_id, "platform": asset["platform"], "format": asset["format"],
            "content_pillar": asset["content_pillar"], "hook": asset["hook"], "caption": asset["caption"],
            "cta": asset["cta"], "hashtags": " ".join(asset.get("hashtags", [])), "utm_link": utm,
            "final_file_path": str(final_path.relative_to(root)), "source_file_path": str(source_path.relative_to(root)),
            "rights_checked": asset["rights_checked"], "ai_label_needed": asset.get("ai_label_needed", False),
            "scheduled_date": asset.get("scheduled_date", ""), "status": "Needs human review"
        })
    csv_path = root / "outputs" / "calendar.csv"
    fieldnames = list(rows[0].keys()) if rows else []
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    log = root / "outputs" / "build_log.txt"
    log.write_text(f"Assets built: {len(rows)}\nUnique assets: {len(seen)}\nCalendar: {csv_path}\nHuman review required before publishing.\n", encoding="utf-8")
    return f"BUILD COMPLETE: {len(rows)} assets rendered. Calendar: {csv_path}. All assets remain 'Needs human review' until approved."
