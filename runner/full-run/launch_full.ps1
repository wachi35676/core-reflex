param([string]$Extra = "")
# Starts launch_full.py as a detached hidden process (as tests\r2\launch_r2_tree.ps1 does). Log: full-run\state\launch_full.out
$py = "C:\Users\wasif\Documents\GitHub\thesis-env-eval\bridges\piqueserver\.venv\Scripts\python.exe"
$tree = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot "state") | Out-Null
$o = Join-Path $PSScriptRoot "state\launch_full.out"
$si = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ShowWindow = [uint16]0}
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine = "cmd.exe /c `"set RUNNER_TREE=$tree&& `"$py`" -B launch_full.py $Extra >> `"$o`" 2>&1`""; CurrentDirectory = $PSScriptRoot; ProcessStartupInformation = $si}
"launch_full rc $($r.ReturnValue) pid $($r.ProcessId) tree $tree"
