#!/bin/bash
# Start a vLLM OpenAI-compatible server for one parser and wait until it is ready.
# Usage: GPU=1 PORT=18001 UTIL=0.15 bash serve.sh <model_dir> <served_name> [extra vllm flags...]
# Uses the vLLM 0.27.1 install from docile_rel/env (read-only use). Writes logs/serve_<name>.log and run/<name>.pid.
# The server runs in its own process group (pid == pgid) so stop_server can kill it with all children.
set -e
MODEL=$1; NAME=$2; shift 2
GPU=${GPU:-1}; PORT=${PORT:-18001}; UTIL=${UTIL:-0.15}
ROOT=~/work/parsers
mkdir -p $ROOT/logs $ROOT/run
if curl -s -o /dev/null http://127.0.0.1:$PORT/v1/models; then echo "port $PORT already serving; refusing to start $NAME"; exit 1; fi
source ~/work/docile_rel/env.sh > /dev/null
cd $ROOT
export CUDA_VISIBLE_DEVICES=$GPU
setsid nohup vllm serve "$MODEL" --served-model-name "$NAME" --port $PORT --host 127.0.0.1 \
  --gpu-memory-utilization $UTIL --attention-backend ${ATTN:-FLASH_ATTN} "$@" \
  > logs/serve_$NAME.log 2>&1 < /dev/null &
PID=$!
echo $PID > run/$NAME.pid
for i in $(seq 1 180); do
  if ! kill -0 $PID 2> /dev/null; then echo "server died"; tail -30 logs/serve_$NAME.log; exit 1; fi
  # ready only when this server reports the expected served model name
  if curl -sf http://127.0.0.1:$PORT/v1/models | grep -q "\"$NAME\""; then echo "ready $NAME on :$PORT (pid $PID)"; exit 0; fi
  sleep 5
done
echo "timeout waiting for server"; kill -- -$PID 2> /dev/null; exit 1
