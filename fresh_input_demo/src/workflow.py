from __future__ import annotations
import csv, json, re, textwrap
from pathlib import Path
from datetime import date, timedelta
from typing import Any
from urllib.parse import urlencode

REQUIRED_FIELDS = ["asset_id", "platform", "format", "content_pillar", "hook", "caption", "cta", "hashtags", "slides", "rights_checked", "target_metric"]
ALLOWED_PLATFORMS = {"Instagram", "YouTube Shorts", "LinkedIn"}
ALLOWED_FORMATS = {"Short video", "Carousel", "Graphic", "Text post"}


UTM_DESTINATION = "https://incubrix.com/"
UTM_CAMPAIGN = "creator_workflow_30day"


def _metric_pair(asset: dict[str, Any]) -> tuple[str, str]:
    """Return a practical primary and secondary metric for the asset format."""
    platform = asset.get("platform", "")
    fmt = asset.get("format", "")
    if fmt == "Short video":
        if platform == "Instagram":
            return "Average watch time", "Shares"
        if platform == "YouTube Shorts":
            return "Average view duration", "Viewed vs. swiped away"
        return "Video views", "Engagement rate"
    if fmt == "Carousel":
        if platform == "Instagram":
            return "Saves", "Shares"
        return "Engagement rate", "Document views"
    if fmt == "Graphic":
        if platform == "Instagram":
            return "Saves", "Shares"
        return "Engagement rate", "Reactions and comments"
    return "Meaningful comments", "UTM-attributed landing-page sessions"


def _tracking_fields(platform: str, asset_id: str) -> dict[str, str]:
    """Create stable campaign tags with a unique creative identifier."""
    source = platform.lower().replace(" ", "_")
    content = asset_id.lower()
    params = {
        "utm_source": source,
        "utm_medium": "social",
        "utm_campaign": UTM_CAMPAIGN,
        "utm_content": content,
    }
    return {
        "utm_source": source,
        "utm_medium": "social",
        "utm_campaign": UTM_CAMPAIGN,
        "utm_content": content,
        "utm_link": f"{UTM_DESTINATION}?{urlencode(params)}",
    }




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

Create exactly 30 platform-specific assets as valid JSON only, with top-level key "assets". Use 10 Short video assets (60 seconds or less), 5 Carousel assets, 5 Graphic assets, and 10 Text post assets. Cover Instagram, YouTube Shorts and LinkedIn. Include these fields on every asset: asset_id, platform, format, content_pillar, hook, caption, cta, hashtags (array), slides (array of objects with title and body; 3-5 items for a carousel, one item for graphics, empty for video/text), video_script (array of 3-6 short scenes with on_screen_text and narration; required for video, empty otherwise), source_claims (array of claims drawn from source input), target_metric (one primary platform/format-appropriate metric to measure), secondary_metric (optional supporting metric), rights_checked (boolean; set false until human review), ai_label_needed (boolean; assess platform rules), scheduled_date (YYYY-MM-DD). Keep claims conservative. Do not invent URLs, historical results or performance figures. If no historical baseline exists, identify a metric to track and state that a numeric threshold must be set after baseline measurement. Return no markdown fences.'''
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
    """
    Refresh source records and calendar metadata without re-rendering media
    files that already exist. Missing media is rendered normally.
    """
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
        signature = re.sub(
            r"\\W+", " ",
            (asset["hook"] + " " + asset["caption"]).lower()
        ).strip()
        if signature in seen:
            raise ValueError(f"Duplicate content detected for {asset_id}")
        seen.add(signature)

        # Backfill metric metadata for older plans without inventing outcomes.
        primary_metric, secondary_metric = _metric_pair(asset)
        asset.setdefault("target_metric", primary_metric)
        asset.setdefault("secondary_metric", secondary_metric)
        asset.setdefault("measurement_window_days", 7)
        asset.setdefault(
            "target_method",
            "Set a numeric threshold after the first 7-day baseline; "
            "no historical performance baseline was supplied."
        )
        asset.setdefault(
            "tracking_status",
            "UTM-tagged; live analytics collection and attribution not verified."
        )

        source_path = source_dir / f"{asset_id}.json"
        source_path.write_text(
            json.dumps(asset, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        asset_folder = out_dir / asset_id
        fmt = asset["format"]
        if fmt == "Short video":
            final_path = asset_folder / f"{asset_id}.mp4"
        elif fmt == "Carousel":
            final_path = asset_folder / "SLIDES.txt"
        elif fmt == "Graphic":
            final_path = asset_folder / f"{asset_id}.png"
        else:
            final_path = asset_folder / f"{asset_id}.txt"

        # Preserve all inspected media. Render only if the expected output is absent.
        if not final_path.exists():
            final_path = render_asset(asset, asset_folder)

        tracking = _tracking_fields(asset["platform"], asset_id)
        rows.append({
            "asset_id": asset_id,
            "platform": asset["platform"],
            "format": asset["format"],
            "content_pillar": asset["content_pillar"],
            "hook": asset["hook"],
            "caption": asset["caption"],
            "cta": asset["cta"],
            "hashtags": " ".join(asset.get("hashtags", [])),
            "landing_page_url": UTM_DESTINATION,
            "utm_source": tracking["utm_source"],
            "utm_medium": tracking["utm_medium"],
            "utm_campaign": tracking["utm_campaign"],
            "utm_content": tracking["utm_content"],
            "utm_link": tracking["utm_link"],
            "target_metric": asset["target_metric"],
            "secondary_metric": asset["secondary_metric"],
            "measurement_window_days": asset["measurement_window_days"],
            "target_method": asset["target_method"],
            "tracking_status": asset["tracking_status"],
            "final_file_path": str(final_path.relative_to(root)),
            "source_file_path": str(source_path.relative_to(root)),
            "rights_checked": asset["rights_checked"],
            "ai_label_needed": asset.get("ai_label_needed", False),
            "scheduled_date": asset.get("scheduled_date", ""),
            "status": "Needs human review"
        })

    csv_path = root / "outputs" / "calendar.csv"
    fieldnames = list(rows[0].keys()) if rows else []
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    log = root / "outputs" / "build_log.txt"
    log.write_text(
        f"Assets in calendar: {len(rows)}\\n"
        f"Unique assets: {len(seen)}\\n"
        f"Existing media reused when present: yes\\n"
        f"Calendar: {csv_path}\\n"
        f"UTM tagging: source/medium/campaign/content\\n"
        f"Analytics collection: not verified\\n"
        f"Human review required before publishing.\\n",
        encoding="utf-8"
    )
    return (
        f"BUILD COMPLETE: {len(rows)} calendar rows refreshed. "
        f"Existing media reused where present. Calendar: {csv_path}. "
        "All assets remain 'Needs human review' until approved."
    )
