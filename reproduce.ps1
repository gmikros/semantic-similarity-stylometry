param(
    [switch]$Full,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$PipelineArgs
)

# Reproduction driver for Windows PowerShell.
# The default path uses shipped artifacts and does not require an API key, R, or a GPU.
# Pass -Full to regenerate embeddings and Cosine Delta outputs from the corpora.
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

& ".\.venv\Scripts\python.exe" -m pip install -r "analysis\requirements.txt"

if ($Full) {
    & ".\.venv\Scripts\python.exe" -m spacy download en_core_web_lg
    & ".\.venv\Scripts\python.exe" "analysis\src\run_all.py" @PipelineArgs
}
else {
    & ".\.venv\Scripts\python.exe" "analysis\src\classify.py"
    & ".\.venv\Scripts\python.exe" "analysis\src\validate_styledistance_extension.py"
}

& ".\.venv\Scripts\python.exe" "analysis\src\build_ieee_access_package.py"

Write-Output "Done. See paper\ieee-access and analysis\output."
