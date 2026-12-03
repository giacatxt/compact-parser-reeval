until [ -f preds/mineru25pro/_done ] || grep -qE "probe produced empty|server died|timeout waiting" logs/run_mineru25pro.log; do sleep 30; done
[ -f preds/mineru25pro/_done ] && bash eval.sh mineru25pro
