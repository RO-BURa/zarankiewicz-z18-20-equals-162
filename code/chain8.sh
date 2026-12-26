#!/bin/bash
# Replaces queue2 (k3 part) + chain6: k3 t9 sweep in parallel with the running t8 sweep, then 60 s CPU repasses.
S=/tmp/zk/scripts; B=/tmp/zk/bin; C=/tmp/zk/cat; L=/tmp/zk/logs/k3a2
export MC_LIMIT=1
split -n r/4 -d $C/n9_64.txt $L/sh_t9_
T9=$(date +%s); P9=""
for f in $L/sh_t9_0?; do $B/mc_lim 3 9 163 2 0 10000 20 < $f > $f.out 2>&1 & P9="$P9 $!"; done
# wait for the t8 sweep started by queue2 (pids given as args)
for p in "$@"; do while kill -0 $p 2>/dev/null; do sleep 30; done; done
cat $L/sh_t8_0?.out | grep '^hard' > $L/hard_t8.txt
echo "t=8 cat=a8_59.txt hard=$(wc -l < $L/hard_t8.txt) sol=$(cat $L/sh_t8_0?.out | grep -c '^solution') $(grep -h excluded $L/sh_t8_0?.out | tr '\n' ' ')" >> $L/summary.txt
$S/repass.sh 3 2 0 10000 k3a2 60 8
wait $P9
cat $L/sh_t9_0?.out | grep '^hard' > $L/hard_t9.txt
echo "t=9 cat=n9_64.txt $(( $(date +%s)-T9 ))s hard=$(wc -l < $L/hard_t9.txt) sol=$(cat $L/sh_t9_0?.out | grep -c '^solution') $(grep -h excluded $L/sh_t9_0?.out | tr '\n' ' ')" >> $L/summary.txt
$S/repass.sh 3 2 0 10000 k3a2 60 9
echo c8-done > /tmp/zk/logs/chain8.done
