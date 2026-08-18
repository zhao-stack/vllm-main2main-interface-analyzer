#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 5 ]]; then
  echo "usage: $0 <vllm-root> <ascend-root> <old-sha> <new-sha> <output-dir>" >&2
  exit 2
fi

vllm_root=$1
ascend_root=$2
old_sha=$3
new_sha=$4
output_dir=$5
ascend_sha=$(git -C "$ascend_root" rev-parse HEAD)

python -m tools.vllm_interface_contracts analyze-range \
  --vllm-root "$vllm_root" \
  --ascend-root "$ascend_root" \
  --old "$old_sha" \
  --new "$new_sha" \
  --expect-ascend-sha "$ascend_sha" \
  --scenario main2main \
  --profile exact-contracts \
  --fail-on never \
  --output-dir "$output_dir"
