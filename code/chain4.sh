#!/bin/bash
S=/tmp/zk/scripts
until [ -f /tmp/zk/logs/queue2.done ]; do sleep 30; done
$S/repass.sh 4 2 0 10000 k4a2 60 6 7 8 9
$S/repass.sh 3 2 0 10000 k3a2 60 7 8 9
echo c4-done > /tmp/zk/logs/chain4.done
