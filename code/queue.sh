#!/bin/bash
S=/tmp/zk/scripts
until grep -q done /tmp/zk/logs/k5s1/summary.txt 2>/dev/null; do sleep 30; done
for t in 4 5 6 7 8 9; do cat /tmp/zk/logs/k5s1/sh_t${t}_0?.out 2>/dev/null | grep '^hard' > /tmp/zk/logs/k5s1/hard_t$t.txt; done
$S/sweep2.sh 4 1 8 10000 k4q8 5:p5.txt 6:p6.txt 7:p7.txt 8:p8.txt 9:p9.txt
$S/sweep2.sh 4 2 0 7 k4q7 6:a6_49.txt 7:p7.txt 8:a8_59.txt 9:n9_64.txt
$S/sweep2.sh 3 1 9 10000 k3q9 6:p6.txt 7:p7.txt 8:p8.txt 9:p9.txt
$S/sweep2.sh 3 2 0 8 k3q8 7:p7.txt 8:a8_59.txt 9:n9_64.txt
echo queue-done > /tmp/zk/logs/queue.done
