#!/bin/bash
# Runs PaddleOCR-VL-1.6 (sharded CPU layout) after the main queue finishes.
cd ~/work/parsers
while pgrep -f "^bash queue_all.sh" > /dev/null; do sleep 30; done
echo "[$(date +%T)] start paddleocrvl16"
if bash run_models.sh paddleocrvl16 > logs/run_paddleocrvl16.log 2>&1; then touch preds/paddleocrvl16/_done; else echo "[$(date +%T)] FAILED paddleocrvl16"; fi
echo "[$(date +%T)] queue_tail done"
