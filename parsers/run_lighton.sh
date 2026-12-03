#!/bin/bash
source ~/work/docile_rel/env.sh > /dev/null
cd ~/work/parsers
bash gpu_monitor.sh 1 logs/gpu_lightonocr2.csv & MON=$!
python run_chat.py --name lightonocr2 --port 18001 --out preds/lightonocr2 --max-side 1540 --temperature 0.2 --top-p 0.9 --max-tokens 4096
kill $MON
