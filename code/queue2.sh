#!/bin/bash
S=/tmp/zk/scripts
$S/sweep2.sh 4 2 0 10000 k4a2 6:a6_49.txt 7:p7.txt 8:a8_59.txt 9:n9_64.txt
$S/sweep2.sh 3 2 0 10000 k3a2 7:p7.txt 8:a8_59.txt 9:n9_64.txt
echo q2-done > /tmp/zk/logs/queue2.done
