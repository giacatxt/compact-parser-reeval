#!/bin/bash
# HunyuanOCR-1.5 retry (eager mode) after queue3 and its evaluations finish.
cd ~/work/parsers
until grep -q "evalq3 done" logs/evalq3.log; do sleep 60; done
rm -rf preds/hunyuanocr15
echo "[$(date +%T)] start hunyuanocr15"
if bash run_models.sh hunyuanocr15 > logs/run_hunyuanocr15.log 2>&1; then echo "[$(date +%T)] done hunyuanocr15"; bash eval.sh hunyuanocr15; else echo "[$(date +%T)] FAILED hunyuanocr15"; fi
echo "[$(date +%T)] queue4 done"
