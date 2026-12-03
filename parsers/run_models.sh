#!/bin/bash
# Run one parser on all 1651 OmniDocBench v1.6 pages with its official settings.
# Usage: bash run_models.sh <model_key>      (logs/run_<key>.log; predictions in preds/<key>/<stem>.md)
# All servers: vLLM 0.27.1, one B300 GPU (GPU=1 by default), gpu-memory-utilization UTIL, 64 concurrent requests.
set -e
ulimit -n $(ulimit -Hn)  # MinerU: 64 page threads x 64 block requests exceed the default 1024 descriptors
KEY=$1
BASE=${KEY%_r2}  # "<key>_r2" repeats a run into preds/<key>_r2 (run-to-run variance)
ROOT=~/work/parsers
cd $ROOT
GPU=${GPU:-1}; UTIL=${UTIL:-0.15}; PORT=${PORT:-18001}; CONC=${CONC:-64}
M=$ROOT/models
HF=~/.cache/huggingface/hub
snap() { ls -d $HF/models--$1/snapshots/* | head -1; }
VENV=$ROOT/env/bin/python
SRV_PY=~/work/docile_rel/env/bin/python

stop_server() {  # kill the server's whole process group; SIGKILL after 60 s
  local pid=$(cat run/$1.pid 2> /dev/null || true)
  if [ -n "$pid" ]; then
    kill -- -$pid 2> /dev/null || kill $pid 2> /dev/null || true
    for i in $(seq 1 30); do kill -0 $pid 2> /dev/null || break; sleep 2; done
    kill -9 -- -$pid 2> /dev/null || true
    sleep 3
  fi
  rm -f run/$1.pid
}
trap 'monitor_stop; stop_server ${KEYSRV:-$KEY}' EXIT
monitor_start() { bash gpu_monitor.sh $GPU logs/gpu_$KEY.csv & MON=$!; }
monitor_stop() { kill $MON 2> /dev/null || true; }
chat() { source ~/work/docile_rel/env.sh > /dev/null; cd $ROOT; python run_chat.py --port $PORT --concurrency $CONC "$@"; }

case $BASE in
lightonocr2)  # card: image-only, longest side 1540, T=0.2, top_p=0.9, max_tokens 4096
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $(snap lightonai--LightOnOCR-2-1B) $KEY \
    --limit-mm-per-prompt '{"image": 1}' --mm-processor-cache-gb 0 --no-enable-prefix-caching --max-model-len 16384
  monitor_start
  chat --name $KEY --out preds/$KEY --max-side 1540 --temperature 0.2 --top-p 0.9 --max-tokens 4096
  ;;
ovisocr2|ovisocr3)  # card: image then prompt, no system, enable_thinking=False, pixels 448^2..2880^2, greedy, 16384 tokens
  DIR=$M/OvisOCR2; [ $BASE = ovisocr3 ] && DIR=$M/OvisOCR3
  ATTN=TRITON_ATTN GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $DIR $KEY --gdn-prefill-backend triton --max-model-len 32768 \
    --limit-mm-per-prompt '{"image": 1}'
  monitor_start
  chat --name $KEY --out preds/$KEY --prompt-file prompt_$BASE.txt --temperature 0 --max-tokens 16384 \
    --extra-body '{"chat_template_kwargs": {"enable_thinking": false}, "mm_processor_kwargs": {"images_kwargs": {"min_pixels": 200704, "max_pixels": 8294400}}}' \
    --postprocess postproc:ovis
  ;;
wevisdoc)  # official scripts/serve_vllm.sh flags + official client (system prompt, T=0, 8192 tokens)
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $M/WeVisDoc-4B $KEY --max-model-len 32768 --max-num-seqs 8 \
    --limit-mm-per-prompt '{"image": 1, "video": 0}' --mm-encoder-tp-mode data --async-scheduling
  monitor_start
  T0=$(date +%s)
  (cd repos/Tencent__WeVisDoc/WeVisDoc-main && $VENV -m wevisdoc.client --image-dir $ROOT/data/images \
     --result-dir $ROOT/preds/_raw_$KEY --workers $CONC --base-url http://127.0.0.1:$PORT/v1 --model $KEY) || true
  echo "{\"wall_sec\": $(( $(date +%s) - T0 ))}" > logs/wall_$KEY.json
  mkdir -p preds/$KEY
  $VENV - << EOF
import os, shutil
src, dst = "preds/_raw_$KEY", "preds/$KEY"
for f in os.listdir(src):
    if f.endswith(".md"):
        shutil.copy(os.path.join(src, f), os.path.join(dst, os.path.splitext(os.path.splitext(f)[0])[0] + ".md"))
print("copied", len(os.listdir(dst)))
EOF
  ;;
xiaomi_e2e)  # official evaluation_pipeline/e2e_img2md.py against our server (README hyperparameters, repetition retry)
  # README serves with --max-model-len 16384 and requests max_tokens 16384; vLLM 0.27.1 rejects that pair (no room
  # for the prompt), so the context is raised to 32768 while the output cap stays at the official 16384.
  ATTN=TRITON_ATTN GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $M/Xiaomi-OCR-0 Xiaomi-OCR-0 --trust-remote-code --max-model-len 32768
  KEYSRV=Xiaomi-OCR-0
  monitor_start
  $VENV -c "import json,os; d='$ROOT/data/images'; open('data/images.jsonl','w').write(''.join(json.dumps({'images':[os.path.join(d,f)]})+'\n' for f in sorted(os.listdir(d))))"
  T0=$(date +%s)
  (cd repos/SeerRay-Lab__Xiaomi-OCR-0/Xiaomi-OCR-0-main && $VENV -m evaluation_pipeline.e2e_img2md \
     --input-jsonl $ROOT/data/images.jsonl --output_dir $ROOT/preds/$KEY --model_path $M/Xiaomi-OCR-0 \
     --served_model_name Xiaomi-OCR-0 --task document --port $PORT --workers $CONC \
     --presence_penalty 0.0 --repetition_penalty 1.0 --max_tokens 16384 --request_timeout 600 \
     --retry-repetitive --retry-presence-penalty 1.5)
  echo "{\"wall_sec\": $(( $(date +%s) - T0 ))}" > logs/wall_$KEY.json
  ;;
xiaomi_2stage)  # official evaluation_pipeline: PaddleX PP-DocLayoutV3 at threshold 0.25, then twostage_img2md (README flags)
  # No Blackwell Paddle GPU build: the layout step runs on CPU (8 worker processes, a copy of the official script with
  # only the device set to cpu). Server context raised to 32768 as for xiaomi_e2e.
  XR=repos/SeerRay-Lab__Xiaomi-OCR-0/Xiaomi-OCR-0-main
  sed 's/device = normalize_device(f"cuda:{gpu_id}")/device = "cpu"/' $XR/evaluation_pipeline/layout_detect_paddlex.py     > $XR/evaluation_pipeline/layout_detect_paddlex_cpu.py
  grep -q 'device = "cpu"' $XR/evaluation_pipeline/layout_detect_paddlex_cpu.py
  $VENV -c "import json,os; d='$ROOT/data/images'; open('data/images.jsonl','w').write(''.join(json.dumps({'images':[os.path.join(d,f)]})+'\n' for f in sorted(os.listdir(d))))"
  T0=$(date +%s)
  if [ ! -s data/layout_xiaomi_th0.25.jsonl ]; then
    (cd $XR && $VENV -m evaluation_pipeline.layout_detect_paddlex_cpu --input_jsonl $ROOT/data/images.jsonl        --output_jsonl $ROOT/data/layout_xiaomi_th0.25.jsonl --model_dir $M/PP-DocLayoutV3 --gpu_ids 0,1,2,3,4,5,6,7        --batch_size 8 --threshold 0.25)
  fi
  T1=$(date +%s)
  ATTN=TRITON_ATTN GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $M/Xiaomi-OCR-0 Xiaomi-OCR-0 --trust-remote-code --max-model-len 32768
  KEYSRV=Xiaomi-OCR-0
  monitor_start
  T2=$(date +%s)
  (cd $XR && $VENV -m evaluation_pipeline.twostage_img2md --input-jsonl $ROOT/data/images.jsonl      --layout-jsonl $ROOT/data/layout_xiaomi_th0.25.jsonl --output_dir $ROOT/preds/$KEY --model_path $M/Xiaomi-OCR-0      --served_model_name Xiaomi-OCR-0 --vlm_gpus 0 --port $PORT --workers $CONC --temperature 0.0 --top_p 0.8      --presence_penalty 0.0 --repetition_penalty 1.0 --max_tokens 16384 --request_timeout 600      --retry-repetitive --retry-presence-penalty 1.5)
  echo "{\"layout_cpu_sec\": $(( T1 - T0 )), \"recognition_sec\": $(( $(date +%s) - T2 ))}" > logs/wall_$KEY.json
  ;;
hunyuanocr15)  # official inference/vLLM/serve.sh flags + batch_infer.py client (doc_parse prompt, greedy, rep. penalty 1.08,
               # 32768 output tokens, official markdown post-processing). --enforce-eager: vLLM 0.27.1 fails CUDA-graph
               # capture for HunYuanVLForConditionalGeneration (forward() missing intermediate_tensors); speed only.
  HR=repos/Tencent-Hunyuan__HunyuanOCR/HunyuanOCR-main
  HF_HUB_OFFLINE=1 GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $(snap tencent--HunyuanOCR) $KEY -tp 1     --limit-mm-per-prompt '{"image":4,"video":0}' --trust-remote-code --max-model-len 131072 --max-num-batched-tokens 131072 --enforce-eager
  monitor_start
  T0=$(date +%s)
  $VENV $HR/inference/vLLM/batch_infer.py --image-dir $ROOT/data/images --out-dir $ROOT/preds/$KEY --ports $PORT     --model $KEY --task-type doc_parse --concurrency $CONC
  echo "{\"wall_sec\": $(( $(date +%s) - T0 ))}" > logs/wall_$KEY.json
  ;;
mineru25pro)  # card: vllm serve --logits-processors MinerULogitsProcessor; MinerUClient(http-client).two_step_extract + json2md
  # The checkpoint ties lm_head to embed_tokens but declares tie_word_embeddings only inside text_config; vLLM 0.27.1
  # reads the top-level flag, leaves lm_head uninitialised and emits token 0 ("!") forever. The -tied directory
  # symlinks the original files and adds the top-level flag to config.json (weights untouched).
  T=$M/MinerU2.5-Pro-2604-1.2B-tied
  if [ ! -f $T/config.json ]; then
    mkdir -p $T; for f in $M/MinerU2.5-Pro-2604-1.2B/*; do [ "$(basename $f)" = config.json ] || ln -sf $f $T/; done
    $VENV -c "import json; c=json.load(open('$M/MinerU2.5-Pro-2604-1.2B/config.json')); c['tie_word_embeddings']=True; json.dump(c, open('$T/config.json','w'), indent=2)"
  fi
  PYTHONPATH=$ROOT/repos/opendatalab__mineru-vl-utils/mineru-vl-utils-main GPU=$GPU PORT=$PORT UTIL=$UTIL \
    bash serve.sh $T $KEY --logits-processors mineru_vl_utils:MinerULogitsProcessor
  monitor_start
  # fail fast if the server still produces garbage (the SDK swallows unparsable layouts as empty pages)
  $VENV run_sdk.py mineru --name $KEY --port $PORT --out preds/_probe_$KEY --concurrency 4 --limit 4
  [ $(cat preds/_probe_$KEY/*.md | wc -c) -gt 200 ] || { echo "mineru probe produced empty output"; exit 1; }
  $VENV run_sdk.py mineru --name $KEY --port $PORT --out preds/$KEY --concurrency $CONC
  ;;
paddleocrvl16)  # card + PaddleX genai config: trust-remote-code, max-model-len 16384, max-num-batched-tokens 131072
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $(snap PaddlePaddle--PaddleOCR-VL-1.6) PaddleOCR-VL-1.6-0.9B \
    --trust-remote-code --max-model-len 16384 --max-num-batched-tokens 131072
  KEYSRV=PaddleOCR-VL-1.6-0.9B
  monitor_start
  # PP-DocLayoutV3 runs on CPU (no Blackwell Paddle GPU build): 8 page shards in parallel, 8 VLM requests each.
  T0=$(date +%s)
  SHARDS=""
  for i in 0 1 2 3 4 5 6 7; do
    $VENV run_sdk.py paddle --name PaddleOCR-VL-1.6-0.9B --port $PORT --out preds/$KEY --concurrency 8 --shard $i/8 \
      > logs/run_${KEY}_shard$i.log 2>&1 &
    SHARDS="$SHARDS $!"
  done
  wait $SHARDS  # not a bare wait: that would also wait for the GPU monitor, which never exits
  echo "{\"wall_sec\": $(( $(date +%s) - T0 ))}" > logs/wall_$KEY.json
  ;;
glmocr)  # official SDK (selfhosted; MaaS cloud upload explicitly disabled). The README's MTP speculative decoding is
         # omitted: the released checkpoint (rev 2e85a62) fails to load MTP weights in vLLM 0.27.1. Greedy outputs are
         # unaffected; throughput may be understated.
  GPU=$GPU PORT=$PORT UTIL=$UTIL bash serve.sh $(snap zai-org--GLM-OCR) $KEY
  monitor_start
  $VENV - << EOF
import os, yaml, glmocr
cfg = yaml.safe_load(open(os.path.join(os.path.dirname(glmocr.__file__), "config.yaml")))
p = cfg["pipeline"]
p["maas"]["enabled"] = False
p["maas"]["api_url"] = "http://127.0.0.1:9/disabled"
p["maas"]["api_key"] = None
p["ocr_api"].update(api_host="127.0.0.1", api_port=$PORT, model="$KEY")
p["max_workers"] = $CONC
p["layout"]["model_dir"] = "$M/PP-DocLayoutV3_safetensors"
p["layout"]["cuda_visible_devices"] = "$GPU"
yaml.safe_dump(cfg, open("glm_config.yaml", "w"), sort_keys=False)
assert yaml.safe_load(open("glm_config.yaml"))["pipeline"]["maas"]["enabled"] is False
print("glm config written (maas disabled)")
EOF
  T0=$(date +%s)
  env/bin/glmocr parse data/images --output preds/_raw_$KEY --config glm_config.yaml --mode selfhosted --no-layout-vis || true
  echo "{\"wall_sec\": $(( $(date +%s) - T0 ))}" > logs/wall_$KEY.json
  mkdir -p preds/$KEY
  $VENV -c "
import os, shutil
src = 'preds/_raw_$KEY'
for d in os.listdir(src):
    f = os.path.join(src, d, d + '.md')
    if os.path.isfile(f): shutil.copy(f, os.path.join('preds/$KEY', d + '.md'))
print('copied', len(os.listdir('preds/$KEY')))"
  ;;
*) echo "unknown model key $KEY"; exit 1 ;;
esac
monitor_stop
stop_server ${KEYSRV:-$KEY}
echo "done $KEY"
