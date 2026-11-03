# IncuBrix Growth Engineer Assessment | Option 2

## Project overview

This repository contains a local-first, AI-assisted social content production workflow prepared for the IncuBrix Growth Engineer Assessment, Option 2: Social Media Marketing and Content Engine.

The workflow takes one long-form source, prepares a structured prompt for an AI-assisted drafting step, validates the resulting content plan, and renders platform-specific assets with a CSV publishing calendar.

**This is an AI-assisted workflow, not a fully autonomous AI generator.** A person uses ChatGPT manually to draft the structured content JSON. The local Python application performs validation, asset rendering, tracking-tag construction, source-file export and calendar generation.

## Current implementation

- 30 content records across Instagram, YouTube Shorts and LinkedIn.
- 10 short videos, 5 carousels, 5 graphics and 10 text posts.
- Ten vertical MP4 videos, each 20 seconds at 720 × 1280 and 24 fps. The current videos are silent, text-led motion graphics. Narration text remains in the editable video scripts; it is not embedded as audio.
- Carousel slides and graphics rendered as PNG files.
- Text-post copy exported as editable TXT files.
- A 30-row `outputs/calendar.csv` with one row per asset.
- Unique asset-level UTM parameters (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content`) and a primary/secondary measurement metric for each asset.
- A structural/media QA inventory and contact sheets under `outputs/qa/`.
- A human-in-the-loop review status. Assets remain `Needs human review` until every required check has been completed.

The latest known Git commit at the time this README was prepared is `aa1bac1` (`Fix video transitions and update asset QA`). Check the repository for newer commits before relying on that identifier.

## Frozen toolchain

- VS Code for editing and running the project.
- Python 3.13.4 in the current development environment (Python 3.10+ is the intended minimum).
- Pillow for image and video-frame generation.
- imageio-ffmpeg for the bundled FFmpeg binary used in MP4 rendering.
- Git and GitHub for version control and reviewer access.
- ChatGPT via the normal interface for the manual AI-assisted content-drafting stage.

The project does not require Docker, a hosted app, a local web server, a cloud tunnel, a paid API, or an API key.

## One-time setup on Windows

Open this repository folder in VS Code. In the integrated PowerShell terminal, run:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, run this in the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Activation is optional. Commands can be run directly with the virtual-environment interpreter as shown below.

## Standard workflow

Run commands from the repository root.

### 1. Add a source input

Replace the sample content in `data/source_input.md` with one long-form source, such as a blog article, transcript, webinar text or product-demo script. Keep a copy of the original source for traceability.

### 2. Prepare the AI drafting prompt

```powershell
.\.venv\Scripts\python.exe run.py prepare
```

This creates `outputs/ai_prompt_pack.txt`. The prompt includes the source input, brand voice, audience, approved public capabilities and claims that must not be presented as available.

### 3. Draft the content plan using the AI-assisted step

Paste the prompt pack into ChatGPT. Review the generated copy and product claims. Save the structured JSON response to:

```text
data/content_plan.json
```

The expected plan contains asset records with hooks, captions, CTAs, hashtags, source claims, slides or video scenes, scheduled dates, rights-review status and measurement metadata. Do not invent performance results, customer testimonials, product features or rights permissions.

### 4. Validate the plan

```powershell
.\.venv\Scripts\python.exe run.py validate
```

Validation checks the plan structure, required fields, platform and format values, asset counts and duplicate content. A structural pass does not constitute editorial, legal, rights or brand approval.

### 5. Build the assets and calendar

```powershell
.\.venv\Scripts\python.exe run.py build
```

The workflow writes rendered files under `outputs/assets/`, source JSON snapshots under `outputs/sources/`, the publishing calendar at `outputs/calendar.csv`, and a build log at `outputs/build_log.txt`.

Where the expected media file already exists, the current workflow reuses it while refreshing the source snapshot and calendar metadata. If source content changes, verify that the corresponding rendered output is also refreshed before using it. Do not assume an old media file reflects an edited content plan unless the build log and file have been checked.

### 6. Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### 7. Validate tracking metadata

If the tracking QA script is present in `outputs/qa/`, run:

```powershell
.\.venv\Scripts\python.exe outputs/qa/validate_tracking.py
```

The validator checks UTM construction and uniqueness and whether target metrics are populated. It does **not** prove that website analytics collect the visits or attribute sign-ups. Live analytics collection has not been verified in this project.

## Asset readiness and review rules

A generated file is not automatically a ready-to-publish asset. Before marking an asset ready, a human reviewer must verify:

1. Source accuracy: names, dates, product descriptions and factual statements match the original source.
2. Brand and platform fit: voice, format, aspect ratio, length, hook and text readability suit the platform.
3. Usefulness: the asset teaches, demonstrates or explains something relevant to the intended audience.
4. Rights: footage, photographs, music, fonts, logos and voices are owned, licensed or used with permission; platform-specific AI labels are applied where required.
5. Measurement: the tracking destination and UTM parameters are correct, and a suitable metric is assigned.
6. Publishing readiness: final media, caption, editable source and scheduled slot are present.

The `rights_checked` field is currently `false` for all 30 content records. Rights verification remains outstanding. The current MP4s are silent; do not describe them as narrated videos. Do not mark assets publish-ready until the remaining reviews have been completed and recorded.

## Current QA evidence

The `outputs/qa/` directory contains the automated inventory, visual contact sheets, tracking validation output and internal random-sample audit materials. Automated checks have reported:

- 30 asset records.
- 55 expected output files found, with no missing files in the reported structural audit.
- No missing required content fields in that structural audit.
- 10 MP4s at 20 seconds and 720 × 1280.
- 30 unique asset-level UTM links and 30 populated primary target metrics in the tracking validation.

These are structural and metadata results, not proof that all 30 assets pass editorial/rights review. The internal random 20-asset sample has been prepared and reviewed provisionally, but a fully passing 17/20 readiness result has **not** been established because rights and other evidence checks remain incomplete.

## Product and market research

- `data/product_market_insight.md` contains the working product and market insight report.
- `data/research_sources.md` records research sources.
- `data/competitor_audit_draft.csv` contains preliminary competitor research.
- `evidence/social_audit/` and `evidence/competitor_audit/` contain dated screenshots of public account pages.

Social follower counts are time-sensitive snapshots. Use the dated screenshots as evidence and do not treat rounded or stale values as exact current counts. Product claims must be limited to features actually observed working in the IncuBrix trial. Features described publicly as coming soon must not be presented as available.

## Audience test: status and integrity

A synthetic preference dataset may be used to test spreadsheet formulas or analysis code, but it is not real audience research and must not be reported as genuine responses.

The required real-audience test is not yet established as complete. The assessment allows either a preference test with at least 20 genuine people from the target audience or publishing at least 10 assets over at least 5 days on accounts the candidate owns and reporting actual results. Any participant recruitment and publication must comply with the assessment rules. Do not contact creators or brands, fabricate responses, or claim engagement that was not measured.

## Content-engine demonstration: outstanding work

The current workflow has been run on the supplied source and has generated the 30-asset plan and outputs. A complete fresh-input demonstration has not yet been documented. Before claiming the live-review requirement is satisfied, record a timed end-to-end run that includes:

1. A genuinely new source input.
2. The manual AI-assisted drafting stage and the saved JSON content plan.
3. Validation and generation of at least 10 platform-specific assets.
4. A refresh run and evidence that duplicates are not introduced.
5. Recovery from one simple, deliberate input failure.
6. Runtime and any tool/API cost, with manual work disclosed.

Do not claim that the entire workflow runs autonomously or that it completes in under 30 minutes until the full process, including manual AI drafting and review, has been timed.

## Remaining submission items

The following items still require completion or final evidence:

- Finish rights, factual-claim, brand-fit and platform-readiness checks for the 30 assets.
- Complete and document the required internal random 20-asset audit, with a defensible pass count and zero rights issues before claiming the minimum threshold.
- Verify the intended landing-page destination and test analytics collection if access is available.
- Complete the genuine audience test and report its real method and results, or explicitly disclose that it is incomplete.
- Complete the 30-day launch kit with workflow, owners, tools, budget, measurable targets and risks.
- Record the unedited product walkthrough (maximum 5 minutes) and technical demonstration (maximum 8 minutes).
- Complete the official submission workbook and its self-check with links to evidence.
- Confirm reviewer access to the private GitHub repository.

## Repository structure

```text
incubrix_option2_engine/
├── data/
│   ├── brand_profile.json
│   ├── content_plan.json
│   ├── source_input.md
│   ├── product_market_insight.md
│   └── research_sources.md
├── evidence/
│   ├── social_audit/
│   └── competitor_audit/
├── outputs/
│   ├── assets/
│   ├── sources/
│   ├── qa/
│   ├── calendar.csv
│   └── build_log.txt
├── src/
│   ├── render.py
│   └── workflow.py
├── tests/
├── requirements.txt
├── run.py
└── README.md
```

Some folders may contain additional QA, backup or review files not shown in this simplified map.

## Integrity and disclosure

- Disclose AI assistance and all manual steps.
- Do not invent followers, engagement, analytics, testimonials, customer names, product capabilities or audience-test results.
- Publish only on accounts you own, and never represent them as official IncuBrix accounts.
- Do not contact creators or brands where prohibited by the assessment.
- Do not include passwords, API keys or other secrets in this repository.
- Record unavailable features or sources with the date, time and supporting evidence.

## Repository

GitHub: https://github.com/Rashmika200-ux/incubrix-option2-content-engine

The repository is private. Ensure the evaluator has been invited with the correct GitHub account before submission.
