# IncuBrix Option 2: Fresh-input engine demonstration evidence

**Evidence date:** 3 November 2026  
**Workspace:** `fresh_input_demo/` (isolated from the original 30-asset workspace)

## 1. New input and content plan

- New source: `Design a Podcast Recording That Is Easy to Repurpose`.
- Prompt pack generated from the isolated workspace.
- Fresh content plan passed structural validation:
  - 30 assets
  - Instagram, LinkedIn and YouTube Shorts
  - 10 short videos
  - 5 carousels and 5 graphics
  - human rights/claim review still required

## 2. First local build

- Build result: `BUILD COMPLETE: 30 calendar rows refreshed.`
- Reported local build time: **74.76 seconds**.
- Calendar rows: 30.
- Unique asset IDs: 30.
- Unique UTM links: 30.
- Target metrics populated: 30.
- Output inventory: 10 MP4, 30 PNG, 15 TXT (10 text-post files plus 5 carousel manifests), plus 30 source JSON records.
- Video metadata checked: 10 videos, each 20 seconds, 720 × 1280, 24 FPS, no audio stream.

## 3. Refresh / reuse test

A second `build` was run against the same fresh workspace.

- Build time: **1.9429146 seconds**.
- Media files unchanged by SHA-256 comparison: **55/55**.
- Calendar rows after refresh: 30.
- Unique asset IDs after refresh: 30.

This demonstrates refresh without unnecessary media re-rendering or duplicate calendar rows for this repeated input.

## 4. Failure and recovery test

A deliberately invalid JSON content plan was temporarily written to the demo workspace.

- Validation rejected the invalid plan.
- Exit code: **1**.
- Error reported: `JSON ERROR: Unexpected UTF-8 BOM (decode using utf-8-sig): line 1 column 1 (char 0)`.
- The backed-up valid content plan was restored in a `finally` block.
- Recovery validation passed.
- Recovery build passed and refreshed 30 calendar rows.

**Interpretation:** failure detection and restoration were demonstrated. The specific error was triggered by a UTF-8 BOM written by PowerShell's `Set-Content -Encoding utf8`, so BOM-tolerant JSON reading remains a worthwhile compatibility improvement.

## 5. Important limitations

- The **74.76-second** measurement is the local build/render stage only. The time spent using ChatGPT manually to draft the JSON plan was not measured. Therefore, this evidence does **not** establish that the complete AI-assisted workflow, from new input through manual AI drafting to final exports, finished in under 30 minutes.
- The videos are silent text-led motion graphics. Narration exists in the editable source scripts but is not embedded in the MP4 files.
- UTM construction and uniqueness were validated; live analytics collection and attribution were not verified.
- Rights checks and final human content review remain pending. Generated assets are not automatically ready to publish.
