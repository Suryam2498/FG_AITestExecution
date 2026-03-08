$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"

$ip = "127.0.0.1"
$port = 7788
$theme = "Ocean"

for ($i = 0; $i -lt $args.Count; $i++) {
    switch -Regex ($args[$i]) {
        "^--?ip$" {
            if ($i + 1 -lt $args.Count) {
                $ip = [string]$args[$i + 1]
                $i++
            }
            continue
        }
        "^--?port$" {
            if ($i + 1 -lt $args.Count) {
                try {
                    $port = [int]$args[$i + 1]
                }
                catch {
                    Write-Error "Invalid port '$($args[$i + 1])'."
                    exit 1
                }
                $i++
            }
            continue
        }
        "^--?theme$" {
            if ($i + 1 -lt $args.Count) {
                $theme = [string]$args[$i + 1]
                $i++
            }
            continue
        }
        default {
            # Ignore unknown args so common shell invocations do not break startup.
        }
    }
}

if (-not (Test-Path $venvPython)) {
    Write-Error "Virtual environment Python not found at '$venvPython'. Create it and install requirements first."
    exit 1
}

Push-Location $projectRoot
try {
    & $venvPython "webui.py" --ip $ip --port $port --theme $theme
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
