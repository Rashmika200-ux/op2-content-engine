FRESH INPUT DEMO SETUP

1. Extract this package into the root of your IncuBrix project, beside run.py.
2. Open PowerShell in that project root.
3. Run: .\setup_fresh_input_demo.ps1
4. Run: .\.venv\Scripts\python.exe .\fresh_input_demo\run.py prepare
5. The isolated workspace will create fresh_input_demo\outputs\ai_prompt_pack.txt.

The setup copies the CURRENT run.py, src folder, and brand_profile.json from your project into a separate workspace. It does not modify your existing data/content_plan.json, source input, outputs, or rendered assets.

The demo deliberately uses the same validator and renderer code as the main project. It is isolated so the new-input run cannot overwrite your original A01-A30 assets.
