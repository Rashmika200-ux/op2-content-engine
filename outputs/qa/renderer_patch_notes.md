# IncuBrix renderer transition patch

## What changed
- Replaced direct crossfading of two text-bearing scenes with fade-out to a text-free branded background, followed by fade-in of the next scene.
- This addresses the text ghosting/double-letter effect visible in A03 and other sampled videos.
- Preserves 720x1280, 24 fps, 20-second duration and low-memory sequential frame streaming.
- Videos remain intentionally silent: the FFmpeg command retains `-an`. Narration remains in the editable `video_script` source JSON but is not embedded as audio.

## Apply
Extract this ZIP into the project root and allow `src/render.py` to be replaced.

## Regenerate only the 10 short videos
Run from the project root in PowerShell:

```powershell
@'
import json
from pathlib import Path
from src.render import render_asset

root = Path.cwd()
plan = json.loads((root / "data" / "content_plan.json").read_text(encoding="utf-8"))
videos = [a for a in plan["assets"] if a.get("format") == "Short video"]

print("VIDEOS TO RE-RENDER:", len(videos))
for asset in videos:
    aid = asset["asset_id"]
    out = root / "outputs" / "assets" / aid
    result = render_asset(asset, out)
    print(aid, "->", result)

print("VIDEO RE-RENDER COMPLETE")
'@ | .\.venv\Scripts\python.exe -
```

This calls `render_asset` only for Short video records. It does not regenerate carousels, graphics or text posts.

## Validate
```powershell
.\.venv\Scripts\python.exe .\asset_qa.py
```
Review transition frames in the updated contact sheet and play A03 around the transition. Verify 20-second duration, 720x1280 resolution and no audio stream (expected).
