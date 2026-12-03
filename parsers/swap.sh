#!/bin/bash
cd ~/work/parsers
until grep -qE "(done|FAILED) glmocr_r2" logs/queue3.log; do sleep 20; done
cp run_models_new.sh run_models.sh
echo swapped $(date +%T)
