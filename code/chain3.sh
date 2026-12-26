#!/bin/bash
S=/tmp/zk/scripts
until grep -q done /tmp/zk/logs/k5a2/summary.txt 2>/dev/null; do sleep 30; done
$S/repass.sh 5 2 0 10000 k5a2 60 7 8 9 6
until [ -f /tmp/zk/logs/queue2.done ]; do sleep 30; done
$S/repass.sh 4 2 0 10000 k4a2 60 6 7 8 9
$S/repass.sh 3 2 0 10000 k3a2 60 7 8 9
$S/sweep2.sh 2 2 0 10000 k2a2 8:p8.txt 9:n9_65.txt
echo c3-done > /tmp/zk/logs/chain3.done
