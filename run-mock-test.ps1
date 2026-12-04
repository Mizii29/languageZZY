$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    $python = (Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    if (-not $python) {
        Write-Error 'Python was not found. Create the project .venv or add Python to PATH.'
        exit 1
    }
}

Push-Location -LiteralPath $PSScriptRoot
try {
    & $python -X utf8 -m zzy test 'mock_test.zzy'
    $result = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $result
