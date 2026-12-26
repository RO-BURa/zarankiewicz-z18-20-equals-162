#!/bin/bash
# after the k2 t8 60 s repass (chain7, pid given) ends, rerun its residual with a 1800 s CPU limit
while kill -0 $1 2>/dev/null; do sleep 30; done
L=/tmp/zk/logs/k2a3; cp $L/hard2_t8.txt $L/hard_t8b.txt
/tmp/zk/scripts/repass.sh 2 3 0 10000 k2a3 1800 8b
echo c9-done > /tmp/zk/logs/chain9.done
