$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$lab='D:\Obsidian\EngineLab-20261222'
$env:PYTHONPATH="$lab\.deps"
$env:NODE_PATH="$lab\node_modules"
$python="$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
& $python lamp.py make
node bench.cjs
& $python lamp.py mi
& $python lamp.py cy
Get-Content ring.pipe | & "$lab\node_modules\.bin\sculta.cmd" eval --strict
