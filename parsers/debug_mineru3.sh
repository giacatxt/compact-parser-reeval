#!/bin/bash
# MinerU2.5-Pro: is the garbage from vLLM (compile/cudagraph/dtype) or the checkpoint? Compare HF transformers vs vLLM eager.
ROOT=~/work/parsers
cd $ROOT
MD=$ROOT/models/MinerU2.5-Pro-2604-1.2B
VLU=$ROOT/repos/opendatalab__mineru-vl-utils/mineru-vl-utils-main
grep -E '"(dtype|torch_dtype|tie_word_embeddings)"' $MD/config.json
echo "=== transformers (GPU1, bf16, text-only)"
CUDA_VISIBLE_DEVICES=1 $ROOT/env/bin/python - << EOF 2>&1 | grep -v Warning | tail -4
import torch
from transformers import AutoProcessor, AutoModelForImageTextToText
p = AutoProcessor.from_pretrained("$MD")
m = AutoModelForImageTextToText.from_pretrained("$MD", dtype=torch.bfloat16).cuda().eval()
msgs = [{"role": "user", "content": [{"type": "text", "text": "What is the capital of France? Answer in one word."}]}]
x = p.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt").to("cuda")
out = m.generate(**x, max_new_tokens=12, do_sample=False)
print("HF TEXT:", repr(p.batch_decode(out[:, x["input_ids"].shape[1]:])[0]))
EOF
stop() { local p=$(cat run/$1.pid 2> /dev/null); [ -n "$p" ] && { kill -- -$p 2> /dev/null; sleep 15; kill -9 -- -$p 2> /dev/null; }; rm -f run/$1.pid; sleep 3; }
for opt in "--enforce-eager" "--enforce-eager --dtype float32"; do
  N=mdbg3; echo "=== vLLM $opt"
  PYTHONPATH=$VLU ATTN=TRITON_ATTN GPU=1 PORT=18002 UTIL=0.15 bash serve.sh $MD $N $opt > /dev/null || { echo "serve failed"; tail -5 logs/serve_$N.log; stop $N; continue; }
  $ROOT/env/bin/python -c "
import openai; c = openai.OpenAI(base_url='http://127.0.0.1:18002/v1', api_key='x')
r = c.chat.completions.create(model='$N', messages=[{'role':'user','content':'What is the capital of France? Answer in one word.'}], max_tokens=12, temperature=0)
print('VLLM TEXT:', repr(r.choices[0].message.content))"
  stop $N
done
echo "debug3 done"
