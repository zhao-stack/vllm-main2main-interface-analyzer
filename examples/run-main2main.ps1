param(
    [Parameter(Mandatory = $true)][string]$VllmRoot,
    [Parameter(Mandatory = $true)][string]$AscendRoot,
    [Parameter(Mandatory = $true)][string]$Old,
    [Parameter(Mandatory = $true)][string]$New,
    [Parameter(Mandatory = $true)][string]$OutputDir
)

$ascendSha = git -C $AscendRoot rev-parse HEAD
if ($LASTEXITCODE -ne 0) {
    throw "Unable to resolve vllm-ascend HEAD: $AscendRoot"
}

python -m tools.vllm_interface_contracts analyze-range `
    --vllm-root $VllmRoot `
    --ascend-root $AscendRoot `
    --old $Old `
    --new $New `
    --expect-ascend-sha $ascendSha.Trim() `
    --scenario main2main `
    --profile exact-contracts `
    --fail-on never `
    --output-dir $OutputDir

exit $LASTEXITCODE
