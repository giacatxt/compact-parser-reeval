#!/bin/bash
# Official OmniDocBench v1.6 end-to-end evaluation (Docker image ghcr.io/zeng-weijun/omnidocbench-eval:repro-ubuntu2204),
# using the image's own configs/end2end.yaml with only the GT/prediction paths replaced.
# Usage: bash eval.sh <model_key>...   -> results/<key>/ (official ./result files + eval.log)
ROOT=~/work/parsers
IMG=ghcr.io/zeng-weijun/omnidocbench-eval:repro-ubuntu2204
for KEY in "$@"; do
  mkdir -p $ROOT/results/$KEY
  echo "[$(date +%T)] eval $KEY"
  docker run --rm --entrypoint bash \
    -v $ROOT/data/OmniDocBench.json:/workspace/gt/OmniDocBench.json:ro \
    -v $ROOT/preds/$KEY:/workspace/data_md/predictions:ro \
    -v $ROOT/results/$KEY:/workspace/result \
    $IMG -c 'sed -e "s#data_path: .*OmniDocBench.*json#data_path: ./gt/OmniDocBench.json#" \
                 -e "s#data_path: ./demo_data/end2end#data_path: ./data_md/predictions#" \
                 configs/end2end.yaml > configs/run.yaml && grep -n "data_path" configs/run.yaml && \
             python pdf_validation.py --config configs/run.yaml' > $ROOT/results/$KEY/eval.log 2>&1
  echo "[$(date +%T)] done $KEY (exit $?)"
done
