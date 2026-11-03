# Internal random-20 asset audit — consolidated findings

**Sample:** 20 unique IDs selected from the supplied content plan. This is an internal rehearsal, not the evaluator's independent random audit.

## Overall result

- 20/20 selected asset records reviewed against the supplied source article and asset JSON.
- 30/30 assets have unique asset-level UTM tags and populated target metric definitions, according to the user's tracking-validator output.
- Analytics receipt / live attribution: **not verified**.
- Rights checks: **all 20 sampled assets remain pending** (`rights_checked=false`). Therefore **0/20 can currently be certified as fully ready-to-publish**. This is an evidence gap, not proof that infringement exists.
- Five of the six videos in this sample were directly inspected in the second ZIP, plus A04 from the first review. All video files checked are 20 seconds, 720×1280, H.264 with no audio stream. Narration in JSON is not embedded in the MP4.
- For the five videos frame-sampled around their scene boundaries in the second ZIP, crossfade transitions briefly display text from both adjacent scenes. This transient double-text effect is a legibility issue. It is most pronounced in A03, A06 and A07.
- Visuals reviewed: A17, A20, A18, A19 and the slides of A13, A14 and A15. These show consistent styling and readable hierarchy at full resolution, without visible clipping or footer collision.
- Two copy corrections identified: A13's hook count, and A30's wording about automation capabilities.

## Consolidated asset results

| Asset | Format | Provisional review result | Main finding / next action |
|---|---|---|---|
| A25 | Text post | Provisional copy/format pass | Tracker fields and source-traceability claims align with source article; coherent LinkedIn post. Rights/font provenance and publication review still pending. |
| A27 | Text post | Provisional copy/format pass | Rights-check guidance for footage, images, fonts, logos, voices and destination AI labels aligns with source article. Rights verification is itself pending; do not treat the guidance as proof the asset is rights-cleared. |
| A04 | Short video | Rework / metadata decision | Source-aligned five-scene vertical text-led video. MP4 has no audio stream although JSON includes narration script. Either add a recorded/licensed narration track or document it consistently as a silent text-led motion graphic; verify transitions and rights. |
| A17 | Graphic | Provisional content/visual pass | Full-size 1080x1350 graphic has readable hierarchy, good contrast and no apparent clipping/overlap. Rights/font provenance and publication review pending. |
| A29 | Text post | Provisional copy/format pass | Weekly content-map guidance is source-aligned and appropriately cautions against filler. Rights verification and final publication review pending. |
| A20 | Graphic | Provisional content/visual pass | Source-aligned measurement guidance; full-resolution graphic readable, strong hierarchy and no visible clipping. Rights/font provenance remains unchecked; confirm target metric in current calendar and analytics destination. |
| A28 | Text post | Provisional copy pass | Well-structured post; source-aligned argument against forcing one source into 30 posts; no unsupported numerical claim. Rights check remains pending; confirm live UTM destination and target metric in calendar. |
| A05 | Short video | Rework recommended | Narration script follows source-map workflow; 20s vertical 720x1280. Transition sample shows brief outgoing/incoming text ghosting. MP4 has no audio stream although narration is present in JSON. Use a clean cut or fade-through-background instead of cross-dissolving text cards; either embed narration or describe it consistently as silent text-led video; verify rights. |
| A01 | Short video | Rework recommended | Message and five-scene structure follow source article; 20s vertical. Sampled transition shows brief overlap/ghosting during card change. MP4 has no audio stream. Clean up text transition; decide whether to add narration or keep silent text-led format; verify rights. |
| A03 | Short video | Rework recommended | Copy and four-scene story are source-aligned; 20s vertical. At 5.0s, title/body from adjacent scenes visibly overlap and reduce legibility. MP4 has no audio stream. Replace text cross-dissolve with hard cut or fade-through-background; inspect all transitions after rerender; verify rights. |
| A18 | Graphic | Provisional content/visual pass | Clear main message, legible body copy, good contrast and spacing at 1080x1350; caption supports source article. Rights/font provenance remains unchecked; verify live UTM and target metric. |
| A30 | Text post | Copy edit required | Useful human-in-the-loop theme, but 'workflow can flag ... unsupported claims and incomplete rights checks' may imply capabilities the current prototype does not implement. Change to normative phrasing such as 'A well-designed workflow should flag...' and avoid implying current engine already performs every check. |
| A14 | Carousel | Provisional content/visual pass | Five slides have consistent styling, readable hierarchy and concise platform-specific explanations; no clipping observed in supplied slides. Rights/font provenance remains unchecked; verify tracking and target metric. |
| A23 | Text post | Provisional copy pass | Clear, coherent explanation of context-preserving clip selection; directly supported by source article. Rights check remains pending; confirm live UTM destination and target metric. |
| A13 | Carousel | Copy edit required | Visually consistent five-slide carousel. Hook says 'five checks', but the content contains four numbered checks: source accuracy, hook/context, platform/readability, rights/tracking. Either change hook to 'Four checks...' or add a genuine fifth check, such as final file + caption + scheduled slot. Recheck slide numbering. |
| A15 | Carousel | Provisional content/visual pass | Five-slide illustrative week map is source-aligned and explicitly says to adapt to source depth; layout consistent and readable. Rights/font provenance remains unchecked; verify tracking and target metric. |
| A22 | Text post | Provisional copy pass | Clear audience-first planning sequence, well structured, source-aligned and no unsupported numeric claims. Rights check remains pending; confirm live UTM destination and target metric. |
| A19 | Graphic | Provisional content/visual pass | Clear hierarchy and readable body text at full resolution; content accurately explains context as part of accuracy. Rights/font provenance remains unchecked; verify tracking and target metric. |
| A07 | Short video | Rework recommended | Source-aligned point and 20s vertical format. Sampled crossfade at 5.0s overlays two scene titles/body texts. MP4 has no audio stream. Replace text cross-dissolve with clean cut or fade-through-background; inspect all transitions after rerender; verify rights. |
| A06 | Short video | Rework recommended | Source-aligned opening/promise structure and 20s vertical format. Sampled crossfade at 5.0s visibly blends both scene texts. MP4 has no audio stream. Replace text cross-dissolve with clean cut or fade-through-background; inspect all transitions after rerender; verify rights. |

## Required corrections

1. **A13:** change the hook from “five checks” to “four checks”. The carousel currently presents four numbered checks.
2. **A30:** use “A well-designed content workflow should flag...” rather than wording that could be read as a claim about what the present prototype already checks.
3. **Videos A01, A03, A05, A06 and A07:** the sampled crossfade boundaries blend outgoing and incoming text. Prefer a hard cut or fade-through-background for text cards, then inspect every transition after rendering.
4. **Videos A01, A03, A05, A06 and A07 plus A04:** all inspected MP4s are silent despite narration strings in JSON. Either add a recorded/licensed voice track or explicitly present them as silent text-led motion graphics. Silence is not expressly prohibited by the assessment, but the deliverable description must be accurate.
5. **Rights:** keep every sampled asset in “Needs human review” until font/template provenance, any third-party media, logo usage and relevant AI-label rules have been checked and evidenced.

## Interpretation of the 85% criterion

The requirement is at least 17 passing assets out of the evaluator's random 20, with zero rights issues. Because rights have not been verified and the identified corrections remain open, this internal review cannot yet report a passing score. Copy/visual checks alone are not enough to count an asset as ready.

## Tracking caveat

The tracking validator confirms unique UTM links and populated target-metric definitions across 30 rows. It explicitly reports `Analytics receipt verified: NO`. Do not report clicks, sign-ups or campaign attribution until a real analytics test or published campaign provides measured evidence.
