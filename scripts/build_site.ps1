param(
    [string]$BuildDir = "build/hf-docs",
    [string]$OutputDir = "build/site-upload",
    [string]$KitDir = ".doc-builder/kit"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot
try {
    if (-not (Get-Command doc-builder -ErrorAction SilentlyContinue)) {
        throw "doc-builder not found. Install it with: pip install git+https://github.com/huggingface/doc-builder.git"
    }
    if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
        throw "Node.js 20 or newer is required."
    }
    if (-not (Test-Path -LiteralPath $KitDir)) {
        throw "doc-builder kit not found at $KitDir. Clone huggingface/doc-builder into .doc-builder first."
    }

    python scripts/prepare_standalone_kit.py --kit-dir $KitDir
    if ($LASTEXITCODE -ne 0) { throw "standalone kit preparation failed with exit code $LASTEXITCODE" }

    $GitBash = "C:\Program Files\Git\bin\bash.exe"
    if (Test-Path -LiteralPath $GitBash) {
        $env:npm_config_script_shell = $GitBash
    }

    doc-builder build deep-rl-course units/zh `
        --build_dir $BuildDir `
        --clean `
        --html `
        --not_python_module `
        --language zh `
        --version main `
        --repo_owner FeFHOG `
        --repo_name deep-rl-class-cn `
        --version_tag_suffix=
    if ($LASTEXITCODE -ne 0) { throw "doc-builder failed with exit code $LASTEXITCODE" }

    python scripts/package_hf_site.py `
        --build-dir $BuildDir `
        --output-dir $OutputDir
    if ($LASTEXITCODE -ne 0) { throw "site packaging failed with exit code $LASTEXITCODE" }
}
finally {
    Pop-Location
}
