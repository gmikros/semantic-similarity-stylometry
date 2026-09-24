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

# Native commands do not reliably honor ErrorActionPreference on Windows PowerShell.
function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Reproduction stopped: $Program exited with code $LASTEXITCODE."
    }
}

if (-not (Test-Path ".venv")) {
    Invoke-Checked -Program 'python' -Arguments @('-m', 'venv', '.venv')
}

$Py = ".\.venv\Scripts\python.exe"
Invoke-Checked -Program $Py -Arguments @('-m', 'pip', 'install', '-r', 'analysis\requirements.txt')

if ($Full) {
    Invoke-Checked -Program $Py -Arguments @('-m', 'spacy', 'download', 'en_core_web_lg')
    Invoke-Checked -Program $Py -Arguments (@('analysis\src\run_all.py') + $PipelineArgs)
}
else {
    Invoke-Checked -Program $Py -Arguments @('analysis\src\classify.py')
    Invoke-Checked -Program $Py -Arguments @('analysis\src\validate_styledistance_extension.py')
}

Invoke-Checked -Program $Py -Arguments @('analysis\src\build_ieee_access_package.py')

Write-Output "Done. See paper\ieee-access and analysis\output."
