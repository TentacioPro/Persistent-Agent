param(
    [string]$ServerPath,
    [string]$ModelPath,
    [ValidateSet('Qwen', 'Gemma', 'Liquid')]
    [string]$Model = 'Qwen',
    [ValidateRange(0, 999)]
    [int]$GpuLayers = 0,
    [switch]$Replace
)

$ErrorActionPreference = 'Stop'

if (-not $ServerPath) {
    $backends = Join-Path $env:USERPROFILE '.lmstudio/extensions/backends'
    $ServerPath = Get-ChildItem -LiteralPath $backends -Directory -ErrorAction SilentlyContinue |
        Where-Object Name -Match '^llama\.cpp-win-x86_64-nvidia-cuda12-avx2-[0-9.]+$' |
        Sort-Object { [version]($_.Name -replace '^.*avx2-', '') } -Descending |
        ForEach-Object { Join-Path $_.FullName 'llama-server.exe' } |
        Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } |
        Select-Object -First 1
}

if (-not $ModelPath) {
    $modelFiles = @{
        Qwen = 'Qwen3-4B-Instruct-2507-Q4_K_M.gguf'
        Gemma = 'gemma-4-E2B-it-Q4_K_M.gguf'
        Liquid = 'LFM2.5-1.2B-Instruct-Q4_K_M.gguf'
    }
    $projectModelDirectory = Join-Path $PSScriptRoot '../.personal-agent'
    $modelDirectory = $env:PERSONAL_AGENT_MODEL_DIR
    if (-not $modelDirectory) {
        $modelDirectory = 'D:/Local-AI-Models/Personal-Agent'
        if (-not (Test-Path -LiteralPath $modelDirectory -PathType Container)) {
            $modelDirectory = $projectModelDirectory
        }
    }
    $ModelPath = Join-Path $modelDirectory $modelFiles[$Model]
    if ($Model -in 'Gemma', 'Qwen' -and $modelDirectory -ne $projectModelDirectory -and -not $PSBoundParameters.ContainsKey('GpuLayers')) {
        $GpuLayers = 6
    }
}

if (-not $ServerPath -or -not (Test-Path -LiteralPath $ServerPath -PathType Leaf)) {
    throw 'llama-server.exe was not found. Pass its path with -ServerPath.'
}
if (-not $ModelPath -or -not (Test-Path -LiteralPath $ModelPath -PathType Leaf)) {
    throw "The model file was not found at $ModelPath. Pass an existing GGUF file with -ModelPath."
}

if ($Replace) {
    $listener = Get-NetTCPConnection -LocalAddress '127.0.0.1' -LocalPort 17853 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        $runningProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $($listener.OwningProcess)"
        if ($runningProcess.Name -ne 'llama-server.exe' -or $runningProcess.CommandLine -notmatch '\s--alias\s+"?personal"?(\s|$)') {
            throw 'Port 17853 is in use by another server.'
        }
        $oldServer = Stop-Process -Id $listener.OwningProcess -PassThru
        if (-not $oldServer.WaitForExit(10000)) {
            throw 'The previous personal model server is still stopping.'
        }
    }
}

& $ServerPath -m $ModelPath --alias personal --host 127.0.0.1 --port 17853 -c 8192 -np 1 -ngl $GpuLayers --reasoning off --no-ui
exit $LASTEXITCODE
