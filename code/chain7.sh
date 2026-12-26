#!/bin/bash
until grep -q '^done' /tmp/zk/logs/k2a3/summary.txt 2>/dev/null; do sleep 30; done
/tmp/zk/scripts/repass.sh 2 3 0 10000 k2a3 60 9 8
echo c7-done > /tmp/zk/logs/chain7.done
