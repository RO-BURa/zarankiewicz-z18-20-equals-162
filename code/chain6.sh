#!/bin/bash
S=/tmp/zk/scripts
$S/repass.sh 3 2 0 10000 k3a2 60 7
until [ -f /tmp/zk/logs/queue2.done ]; do sleep 30; done
$S/repass.sh 3 2 0 10000 k3a2 60 8 9
echo c6-done > /tmp/zk/logs/chain6.done
