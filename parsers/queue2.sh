#!/bin/bash
# Second queue (SDK pipelines); starts after queue.sh finishes.
cd ~/work/parsers
while pgrep -f "^bash queue.sh" > /dev/null; do sleep 30; done
for spec in paddleocrvl16:PP-DocLayoutV3 glmocr:PP-DocLayoutV3_safetensors mineru25pro:MinerU2.5-Pro-2604-1.2B; do
  key=${spec%%:*}; dir=${spec##*:}
  while [ ! -f models/$dir/.complete ]; do sleep 30; done
  echo "[$(date +%T)] start $key"
  bash run_models.sh $key > logs/run_$key.log 2>&1 || echo "[$(date +%T)] FAILED $key"
  echo "[$(date +%T)] end $key"
done
echo "[$(date +%T)] queue2 done"
