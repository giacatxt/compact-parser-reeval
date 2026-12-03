#!/bin/bash
# GLM-OCR repeat run: same second pass as retry.sh (re-run pages that failed with HTTP 500), then score and compare.
# The first pass finished (1649 pages copied); run_models.sh hit a syntax error afterwards because the script file was
# replaced while bash was still reading it, so its stop/cleanup lines did not run.
ROOT=~/work/parsers
cd $ROOT
GPU=${GPU:-1}; UTIL=${UTIL:-0.15}; PORT=${PORT:-18001}
HF=~/.cache/huggingface/hub
snap() { ls -d $HF/models--$1/snapshots/* | head -1; }
log() { echo "[$(date +%T)] $*"; }
stop_server() {
  local pid=$(cat run/$1.pid 2> /dev/null || true)
  if [ -n "$pid" ]; then
    kill -- -$pid 2> /dev/null || kill $pid 2> /dev/null || true
    for i in $(seq 1 30); do kill -0 $pid 2> /dev/null || break; sleep 2; done
    kill -9 -- -$pid 2> /dev/null || true
    sleep 3
  fi
  rm -f run/$1.pid
}
K=glmocr_r2
d=data/missing_$K; rm -rf $d; mkdir -p $d
for f in data/images/*; do b=$(basename "$f"); s="${b%.*}"; [ -f "preds/$K/$s.md" ] || ln -s "$ROOT/$f" "$d/$b"; done
n=$(ls $d | wc -l); log "$K missing $n"
if [ "$n" -gt 0 ]; then
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $(snap zai-org--GLM-OCR) $K && {
    $ROOT/env/bin/glmocr parse $d --output preds/_raw_${K}_retry --config glm_config.yaml --mode selfhosted --no-layout-vis || true
    for x in preds/_raw_${K}_retry/*/; do s=$(basename "$x"); [ -f "$x/$s.md" ] && cp "$x/$s.md" "preds/$K/$s.md"; done
  }
  stop_server $K
fi
log "$K now $(ls preds/$K | grep -c '\.md$')"
bash eval.sh $K
env/bin/python stats2.py results preds results/stats2.json ovisocr3:ovisocr3_r2,glmocr:glmocr_r2 > logs/stats2_final.log 2>&1
tail -n 4 logs/stats2_final.log
log "retry_glm_r2 done"
