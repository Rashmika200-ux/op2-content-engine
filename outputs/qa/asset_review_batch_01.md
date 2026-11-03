# IncuBrix internal asset review — batch 1

Review sample: A25, A27, A04, A17, A29  
Basis: supplied `review_batch_01.zip`, the included source article, per-asset JSON, rendered text/image/video files.

## Review summary

No obvious unsupported factual or numerical claim was identified in these five assets. The copy is generally consistent with the supplied source article. None should yet be marked fully ready to publish because UTM tracking and a per-asset target metric were not included in the supplied review bundle, and the rights/review metadata remains unchecked.

| Asset | Content/source accuracy | Format/visual review | Outstanding evidence or action | Provisional verdict |
|---|---|---|---|---|
| A25 | PASS. Tracker fields and traceability points are supported by the source article. | PASS for LinkedIn text-post structure; concise hook, explanatory copy and CTA. | Verify UTM link and target metric in calendar/export; complete rights/brand review. | NEEDS EVIDENCE |
| A27 | PASS. Rights checks for footage, photographs, music, fonts, logos and voices, plus destination-specific AI labels, are explicitly covered by the source article. | PASS for LinkedIn text-post structure. | Verify UTM link and target metric; confirm all visual/font assets and AI-label requirements before publication. | NEEDS EVIDENCE |
| A04 | PASS for message/source alignment. All five narration lines match the educational source. | PASS for vertical 9:16 layout and first-frame hook. Five scenes are visible in the supplied render. | The MP4 contains a video stream only; no audio stream is present, although the JSON contains narration text. Either add the narrated audio or explicitly revise the asset script/documentation to describe it as a silent text-led motion graphic. Verify UTM and target metric. | NEEDS REWORK / EVIDENCE |
| A17 | PASS. Source-map fields (section/timestamp, idea, context, format) are supported by the article. | PASS. 1080x1350 graphic, readable hierarchy, no apparent clipping or overlap. | Verify UTM and target metric; complete font/brand/rights check. | NEEDS EVIDENCE |
| A29 | PASS. Weekly map, adapting schedule to source depth, and avoiding filler are supported by the article. | PASS for LinkedIn text-post structure; relevant hook and CTA. | Verify UTM and target metric; complete rights/brand review. | NEEDS EVIDENCE |

## Important technical observation: A04

`A04.mp4` is 20.0 seconds, 720x1280 H.264. Its container has one video stream and no audio stream. The asset JSON contains five narration strings. The rendered video displays five text scenes with a progress bar. Do not claim that voiceover is present. The video can remain a silent text-led motion graphic if its source metadata and presentation are made consistent, but adding a human-recorded or properly licensed voiceover would make it more complete.

## Batch 1 result

- Sample size: 5
- Clear source/content mismatches: 0 identified
- Clear visual clipping/overlap in inspected A17/A04: 0 identified
- Assets fully cleared for publication: 0 at this stage
- Main common blockers: per-asset tracking link and target metric not evidenced in this bundle; rights and human-review status remain pending.

## Next evidence needed

Inspect the corresponding rows in `outputs/calendar.csv` for A25, A27, A04, A17 and A29. Confirm each row has a valid destination URL with UTM parameters and a specific target metric. Do not treat generated UTM strings as verified analytics; clicks/sign-ups can only be reported after measurement.
