#!/bin/bash
# Second pass for pages the first run did not produce (2026-12-02):
#   wevisdoc : 25 pages hit finish_reason=length at the client default 8192 tokens; the official client drops them and
#              its README says to raise --max-tokens. Re-run only the missing pages (client skips existing results)
#              with --max-tokens 16384 (server context 32768).
#   glmocr   : 2 pages failed with HTTP 500 / read timeout under load; re-run just those pages.
#   xiaomi_e2e: full re-run with the corrected server context (see run_models.sh).
# Usage: bash retry.sh   (log: logs/retry.log)
ROOT=~/work/parsers
cd $ROOT
GPU=${GPU:-1}; UTIL=${UTIL:-0.15}; PORT=${PORT:-18001}; CONC=${CONC:-64}
M=$ROOT/models; VENV=$ROOT/env/bin/python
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
missing_dir() {  # $1 = preds key -> data/missing_<key>/ with symlinks to images lacking preds/<key>/<stem>.md
  local d=data/missing_$1; rm -rf $d; mkdir -p $d
  for f in data/images/*; do
    b=$(basename "$f"); s="${b%.*}"
    [ -f "preds/$1/$s.md" ] || ln -s "$ROOT/$f" "$d/$b"
  done
  echo $(ls $d | wc -l)
}

# ---- WeVisDoc
n=$(missing_dir wevisdoc); log "wevisdoc missing $n"
if [ "$n" -gt 0 ]; then
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $M/WeVisDoc-4B wevisdoc --max-model-len 32768 --max-num-seqs 8 \
    --limit-mm-per-prompt '{"image": 1, "video": 0}' --mm-encoder-tp-mode data --async-scheduling && {
    (cd repos/Tencent__WeVisDoc/WeVisDoc-main && $VENV -m wevisdoc.client --image-dir $ROOT/data/missing_wevisdoc \
       --result-dir $ROOT/preds/_raw_wevisdoc --workers $CONC --base-url http://127.0.0.1:$PORT/v1 --model wevisdoc \
       --max-tokens 16384) || true
    for f in preds/_raw_wevisdoc/*.md; do b=$(basename "$f"); s="${b%.*}"; s="${s%.*}"; [ -f preds/wevisdoc/$s.md ] || cp "$f" preds/wevisdoc/$s.md; done
  }
  stop_server wevisdoc
  log "wevisdoc now $(ls preds/wevisdoc | grep -c '\.md$')"
fi

# ---- GLM-OCR
n=$(missing_dir glmocr); log "glmocr missing $n"
if [ "$n" -gt 0 ]; then
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $(snap zai-org--GLM-OCR) glmocr && {
    $ROOT/env/bin/glmocr parse data/missing_glmocr --output preds/_raw_glmocr_retry --config glm_config.yaml \
      --mode selfhosted --no-layout-vis || true
    for d in preds/_raw_glmocr_retry/*/; do s=$(basename "$d"); [ -f "$d/$s.md" ] && cp "$d/$s.md" "preds/glmocr/$s.md"; done
  }
  stop_server glmocr
  log "glmocr now $(ls preds/glmocr | grep -c '\.md$')"
fi

# ---- Xiaomi-OCR-0 e2e (full run)
rm -rf preds/xiaomi_e2e
log "xiaomi_e2e start"
bash run_models.sh xiaomi_e2e > logs/run_xiaomi_e2e.log 2>&1 && touch preds/xiaomi_e2e/_done
log "xiaomi_e2e end: $(ls preds/xiaomi_e2e 2> /dev/null | grep -c '\.md$') md, $(grep -c '^FAIL' logs/run_xiaomi_e2e.log) FAIL"
log "retry done"
