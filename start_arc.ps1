param([string]$Python = 'D:\emu\.venv_arc3102\Scripts\python.exe')
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Python)) { throw "Python not found: $Python. Use -Python with your ARC 3.10.2 interpreter." }
& $Python (Join-Path $PSScriptRoot 'arc_server.py')
exit $LASTEXITCODE
