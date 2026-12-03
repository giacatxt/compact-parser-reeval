#!/bin/bash
# Isolate MinerU2.5-Pro "!!!!" outputs: try (attention backend) x (logits processor on/off) on 2 pages.
ROOT=~/work/parsers
cd $ROOT
VLU=$ROOT/repos/opendatalab__mineru-vl-utils/mineru-vl-utils-main
mkdir -p data/dbg; ls data/images | head -2 | while read f; do ln -sf "$ROOT/data/images/$f" "data/dbg/$f"; done
stop() { local p=$(cat run/$1.pid 2> /dev/null); [ -n "$p" ] && { kill -- -$p 2> /dev/null; sleep 15; kill -9 -- -$p 2> /dev/null; }; rm -f run/$1.pid; sleep 3; }
for cfg in "FLASH_ATTN nolp" "TRITON_ATTN lp" "TRITON_ATTN nolp"; do
  set -- $cfg; A=$1; LP=$2; N=mdbg_${A}_$LP
  extra=""; [ $LP = lp ] && extra="--logits-processors mineru_vl_utils:MinerULogitsProcessor"
  echo "=== $A $LP"
  PYTHONPATH=$VLU ATTN=$A GPU=1 PORT=18002 UTIL=0.15 bash serve.sh $ROOT/models/MinerU2.5-Pro-2604-1.2B $N $extra || { echo "serve failed"; stop $N; continue; }
  rm -rf preds/$N; env/bin/python run_sdk.py mineru --name $N --port 18002 --images data/dbg --out preds/$N --concurrency 2 > /dev/null 2>&1
  for f in preds/$N/*.md; do echo "--- $(basename "$f") $(wc -c < "$f") bytes"; head -c 300 "$f"; echo; done
  stop $N
done
echo "debug done"
