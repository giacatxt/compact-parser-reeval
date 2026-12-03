#!/bin/bash
# Revision runs (2026-12-02): Xiaomi two-stage, HunyuanOCR-1.5, and repeat runs for run-to-run variance.
cd ~/work/parsers
for k in xiaomi_2stage hunyuanocr15 ovisocr3_r2 glmocr_r2; do
  echo "[$(date +%T)] start $k"
  if bash run_models.sh $k > logs/run_$k.log 2>&1; then echo "[$(date +%T)] done $k"; else echo "[$(date +%T)] FAILED $k"; fi
done
echo "[$(date +%T)] queue3 done"
