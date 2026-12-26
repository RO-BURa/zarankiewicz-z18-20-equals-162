#!/bin/bash
# usage: runk.sh k [tlist]  -> runs mc_prog for each t with 4 shards, logs
k=$1; shift; TS=${@:-3 4 5 6 7 8 9 10}; B=/tmp/zk/bin; C=/tmp/zk/cat; L=/tmp/zk/logs/k$k; mkdir -p $L
export MC_PROGRESS=1
for t in $TS; do
  split -n r/4 -d $C/p$t.txt $L/sh_t${t}_
  S=$(date +%s)
  for f in $L/sh_t${t}_0?; do
    $B/mc_prog $k $t 163 1 0 10000 20 < $f > $f.out 2> $f.err &
  done; wait
  echo "t=$t $(( $(date +%s)-S ))s $(cat $L/sh_t${t}_0?.out | tr '\n' ' ')" >> $L/summary.txt
done
echo done >> $L/summary.txt
