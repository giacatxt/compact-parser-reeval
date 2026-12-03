#!/bin/bash
# Unified sequential queue on GPU1. A model starts once its weights are marked complete (models/<dir>/.complete).
cd ~/work/parsers
for spec in ovisocr3:OvisOCR3 ovisocr2:OvisOCR2 paddleocrvl16:PP-DocLayoutV3 glmocr:PP-DocLayoutV3_safetensors \
            wevisdoc:WeVisDoc-4B xiaomi_e2e:Xiaomi-OCR-0 mineru25pro:MinerU2.5-Pro-2604-1.2B; do
  key=${spec%%:*}; dir=${spec##*:}
  [ -f preds/$key/_done ] && continue
  while [ ! -f models/$dir/.complete ]; do sleep 30; done
  echo "[$(date +%T)] start $key"
  if bash run_models.sh $key > logs/run_$key.log 2>&1; then touch preds/$key/_done; else echo "[$(date +%T)] FAILED $key"; fi
  echo "[$(date +%T)] end $key"
done
echo "[$(date +%T)] queue done"
