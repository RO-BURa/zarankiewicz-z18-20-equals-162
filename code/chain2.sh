#!/bin/bash
until [ -f /tmp/zk/logs/queue.done ]; do sleep 30; done
/tmp/zk/scripts/repass.sh 5 1 0 10000 k5s1 60 7 8 6 5
echo chain2-done > /tmp/zk/logs/chain2.done
