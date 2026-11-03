$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$demoRoot = Join-Path $projectRoot 'fresh_input_demo'

if (Test-Path $demoRoot) {
    throw "The folder '$demoRoot' already exists. Rename or back it up before running this setup script; nothing was overwritten."
}

New-Item -ItemType Directory -Force -Path (Join-Path $demoRoot 'src') | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $demoRoot 'data') | Out-Null

Copy-Item (Join-Path $projectRoot 'run.py') (Join-Path $demoRoot 'run.py')
Copy-Item (Join-Path $projectRoot 'src\*') (Join-Path $demoRoot 'src') -Recurse -Force
Copy-Item (Join-Path $projectRoot 'data\brand_profile.json') (Join-Path $demoRoot 'data\brand_profile.json')
Copy-Item (Join-Path $projectRoot 'demo_source_input.md') (Join-Path $demoRoot 'data\source_input.md')

Write-Host "Fresh-input demo workspace created: $demoRoot"
Write-Host "Original project data and outputs were not modified."
Write-Host "Next: run .\.venv\Scripts\python.exe .\fresh_input_demo\run.py prepare from the project root."
