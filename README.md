# IncuBrix Growth Engineer Assessment | Option 2

A local-first, low-resource content production and QA workflow. No Docker, no hosted app, no local web server, no cloud tunnel, and no paid API are required.

## Frozen toolchain

- VS Code: edit and run the project
- Python 3.10+: workflow, validation, CSV export
- Pillow: image and video-frame generation
- imageio-ffmpeg: bundled FFmpeg binary for MP4 rendering
- GitHub: version control and reviewer access
- ChatGPT (manual human-in-the-loop stage): draft and adapt content from source input; AI use is disclosed

The project intentionally uses no API key. The workflow creates a prompt pack from one source input; a human uses the free ChatGPT interface for the AI drafting stage, saves the returned structured content, and the local Python workflow validates, renders, de-duplicates and exports it. Do not describe this as fully autonomous generation.

## One-time setup (Windows PowerShell)

1. Install Python 3.10 or newer and VS Code if not already installed.
2. Open this folder in VS Code.
3. In the VS Code terminal, run:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, use this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Workflow

1. Put one long-form source (blog, transcript, webinar, or demo script) in `data/source_input.md`.
2. Run `python run.py prepare` to create a prompt pack in `outputs/`.
3. Paste the prompt pack into ChatGPT, review all product claims against the product, and save its JSON response as `data/content_plan.json`.
4. Run `python run.py validate` to check required fields, duplicates, platforms and counts.
5. Run `python run.py build` to produce graphics, videos, final captions, and `outputs/calendar.csv`.
6. Run `python -m unittest discover -s tests -v` to run the tests.

## Important submission integrity notes

- Only claim features that were actually observed in the product. The public website marks some capabilities as coming soon; see `data/brand_profile.json`.
- Do not invent audience-test responses or performance results. Collect real, consented responses and report the sample size and method.
- Publish only on accounts you own and do not present them as IncuBrix's official accounts.
- Do not contact creators or brands as prohibited by the brief. Confirm a compliant route for recruiting preference-test participants if needed.
- Every generated asset must be reviewed by a human before it is labelled ready to publish.

## Folder map

- `data/brand_profile.json`: approved public positioning and claim restrictions
- `data/source_input.md`: sample source input; replace with a real long-form source
- `data/research_sources.md` and `data/competitor_audit_draft.csv`: preliminary public research; verify live follower counts and account data before submission
- `data/content_plan.json`: generated, reviewed content plan (created by the AI-assisted drafting step)
- `src/`: deterministic local generation and QA code
- `outputs/`: rendered assets, source copies, logs, and `calendar.csv`
- `tests/`: repeatable checks

## Run without activating the virtual environment (PowerShell)

After setup, commands can be run directly with the venv Python, so activation policy is not a blocker:

```powershell
.\.venv\Scripts\python.exe run.py prepare
.\.venv\Scripts\python.exe run.py validate
.\.venv\Scripts\python.exe run.py build
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Current status

This is the frozen project scaffold. Product observations, account audit numbers, the final 30 asset copy, preference-test results, launch targets and the two unedited demo videos must be backed by actual evidence before submission.
