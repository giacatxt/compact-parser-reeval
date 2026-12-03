#!/bin/bash
# MinerU2.5-Pro garbage output: text-only sanity check, then vision-encoder attention backends.
ROOT=~/work/parsers
cd $ROOT
VLU=$ROOT/repos/opendatalab__mineru-vl-utils/mineru-vl-utils-main
IMG=$(ls -d $ROOT/data/dbg/* | head -1)
stop() { local p=$(cat run/$1.pid 2> /dev/null); [ -n "$p" ] && { kill -- -$p 2> /dev/null; sleep 15; kill -9 -- -$p 2> /dev/null; }; rm -f run/$1.pid; sleep 3; }
probe() {  # $1 served name
  $ROOT/env/bin/python - "$1" "$IMG" << 'EOF'
import sys, base64, openai
name, img = sys.argv[1], sys.argv[2]
c = openai.OpenAI(base_url="http://127.0.0.1:18002/v1", api_key="x")
r = c.chat.completions.create(model=name, messages=[{"role": "user", "content": "What is the capital of France? Answer in one word."}], max_tokens=16, temperature=0)
print("TEXT:", repr(r.choices[0].message.content))
b64 = base64.b64encode(open(img, "rb").read()).decode()
r = c.chat.completions.create(model=name, max_tokens=200, temperature=0, messages=[{"role": "user", "content": [
    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}}, {"type": "text", "text": "\nLayout Detection:"}]}])
print("IMAGE:", repr(r.choices[0].message.content[:300]))
EOF
}
for enc in "" TORCH_SDPA TRITON_ATTN; do
  N=mdbg2_${enc:-default}; extra=""; [ -n "$enc" ] && extra="--mm-encoder-attn-backend $enc"
  echo "=== encoder backend: ${enc:-default}"
  PYTHONPATH=$VLU ATTN=TRITON_ATTN GPU=1 PORT=18002 UTIL=0.15 bash serve.sh $ROOT/models/MinerU2.5-Pro-2604-1.2B $N \
    --logits-processors mineru_vl_utils:MinerULogitsProcessor $extra > /dev/null || { echo "serve failed"; tail -5 logs/serve_$N.log; stop $N; continue; }
  probe $N
  stop $N
done
echo "debug2 done"
