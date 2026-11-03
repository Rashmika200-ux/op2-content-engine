# IncuBrix tracking and target-metric update

## Files in this update
- `data/content_plan.json`: adds per-asset `target_metric`, `secondary_metric`, `measurement_window_days`, `target_method`, and `tracking_status`.
- `src/workflow.py`: builds unique asset-level UTM links and the added KPI columns; reuses existing rendered assets if their expected files are present, and renders only missing outputs.
- `outputs/calendar.csv`: refreshed 30-row calendar.
- `outputs/sources/A01.json` through `A30.json`: source records refreshed with the same metric metadata.

## UTM convention
- Destination: `https://incubrix.com/`
- `utm_source`: normalized platform (`instagram`, `youtube_shorts`, `linkedin`)
- `utm_medium`: `social`
- `utm_campaign`: `creator_workflow_30day`
- `utm_content`: unique lowercase asset ID (`a01` through `a30`)

`utm_content` is the creative-level identifier. Google Analytics documents it as the parameter used to distinguish creative/content variants that point to the same destination URL.

## Metric selection
- Instagram short video: Average watch time.
- YouTube Shorts: Average view duration.
- LinkedIn short video: Video views.
- Instagram carousel/graphic: Saves.
- LinkedIn carousel/graphic: Engagement rate.
- LinkedIn text post: Meaningful comments.
- Secondary measures retain platform engagement and UTM-attributed landing-page sessions where appropriate.

## Important limitations
1. The numeric target for each KPI is not invented. The plan is to establish a first 7-day baseline and set numeric thresholds in the launch kit after actual performance data exists.
2. The current UTM links are generated and structurally validated. Live analytics collection, GA4 property configuration, form-completion events, and attribution have NOT been verified.
3. Put the UTM link in the actual published post/caption or first comment, according to the platform's format and account policy. A UTM in the calendar alone does not create clicks or analytics events.
4. The official public IncuBrix homepage currently exposes a waitlist/Get Started path. This update uses the homepage as a conservative, known official destination rather than inventing a signup URL. Confirm the preferred conversion path with IncuBrix before publishing.
5. Existing rendered MP4/PNG/TXT files are not included in this ZIP and are not modified by this update.

## Recommended application steps
1. Back up the current `data/content_plan.json`, `src/workflow.py`, `outputs/calendar.csv`, and `outputs/sources` folder.
2. Extract this ZIP into the project root and allow those matching files to be replaced.
3. Run `python run.py validate`.
4. Run `python run.py build`. The revised workflow reuses existing media files when present, so it should refresh metadata without re-rendering those files.
5. Run `python -m unittest discover -s tests -v`.
6. Inspect `outputs/calendar.csv` and `outputs/build_log.txt`; verify 30 rows and 30 unique `utm_content` values.
7. Commit and push the updated files.

## What this does not claim
- It does not claim that any post has been published.
- It does not claim that clicks, visits, leads, or signups have occurred.
- It does not claim that the website's analytics property is configured.
- It does not approve rights, content claims, or publication readiness.
