#!/bin/bash
# Scores each revision run with the official container as soon as queue3.sh finishes it.
cd ~/work/parsers
for k in xiaomi_2stage hunyuanocr15 ovisocr3_r2 glmocr_r2; do
  until grep -qE "(done|FAILED) $k\$" logs/queue3.log; do sleep 60; done
  if grep -q "done $k\$" logs/queue3.log; then bash eval.sh $k; else echo "[$(date +%T)] skip $k (run failed)"; fi
done
echo "[$(date +%T)] evalq3 done"
