param(
    [switch]$AI
)

Set-Location $PSScriptRoot

$ErrorActionPreference = "Stop"

# Variables
$pythonPath = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$dataPath = Join-Path $PSScriptRoot "data"
$jobPath = Join-Path $dataPath "job.txt"
$mainPath = Join-Path $PSScriptRoot "main.py"

try {

    # Ensure data directory exists
    if (-not (Test-Path -LiteralPath $dataPath)) {
        New-Item -Path $dataPath -ItemType Directory -Force | Out-Null
    }
    

    if (-not (Test-Path -LiteralPath $pythonPath)) {
        throw "Virtual environment not found. Run: python -m venv .venv"
    }

    if (-not (Test-Path -LiteralPath $mainPath)) {
        throw "main.py script not found"
    }
    
    # Retrieve clipboard contents
    $clipboard = Get-Clipboard -Raw

    if ([string]::IsNullOrWhiteSpace($clipboard)) {
        throw "Clipboard is empty. Copy the Linkedin job page first."
    }

    # Save clipboard contents
    Set-Content -LiteralPath $jobPath -Value $clipboard -Encoding UTF8

    # Build Python Arguments
    $pythonArgs = @($mainPath)

    if ($AI) {
        $pythonArgs += "--ai"
    }

    # Run the Python script
    & $pythonPath @pythonArgs

    if ($LASTEXITCODE -ne 0) {
        throw "Python script exited with code $LASTEXITCODE."
    }

    exit 0

}
catch {
    Write-Host "Error: $_" -ForegroundColor Red
    exit 1
}




