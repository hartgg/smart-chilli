$ErrorActionPreference = 'Stop'
$env:USE_MOCK_MODEL = '0'
$projectPath = $PSScriptRoot
$pythonPath = [IO.Path]::GetFullPath((Join-Path $projectPath '..\..\.venv\Scripts\python.exe'))
$frontendPath = Join-Path $projectPath 'frontend'
$apiProcess = $null
try {
    if (-not (Test-NetConnection 127.0.0.1 -Port 8000 -InformationLevel Quiet -WarningAction SilentlyContinue)) {
        $apiProcess = Start-Process -FilePath $pythonPath -ArgumentList '-m uvicorn app.main:app --host 127.0.0.1 --port 8000' -WorkingDirectory $projectPath -WindowStyle Hidden -PassThru
    }
    Set-Location $frontendPath
    if (-not (Test-Path -LiteralPath (Join-Path $frontendPath '.next\BUILD_ID'))) {
        & npm.cmd run build
        if ($LASTEXITCODE -ne 0) { throw 'Next.js build failed' }
    }
    Write-Host 'Open http://localhost:3000 or http://YOUR-WIFI-IP:3000 on mobile'
    & npm.cmd run start
} finally {
    if ($apiProcess -and -not $apiProcess.HasExited) { Stop-Process -Id $apiProcess.Id }
}
