#!/bin/bash
# Sample GPU memory/utilization once per second until killed. Usage: bash gpu_monitor.sh <gpu_index> <out.csv>
echo "time,gpu,mem_used_mib,util_pct" > "$2"
while true; do
  nvidia-smi -i "$1" --query-gpu=timestamp,index,memory.used,utilization.gpu --format=csv,noheader,nounits >> "$2"
  sleep 1
done
