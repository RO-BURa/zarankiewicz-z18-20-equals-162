#!/bin/bash
# usage: sweep.sh k limit tag [tlist]
k=$1; lim=$2; tag=$3; shift 3; TS=${@:-4 5 6 7 8 9 10}; B=/tmp/zk/bin; C=/tmp/zk/cat; L=/tmp/zk/logs/$tag; mkdir -p $L
export MC_LIMIT=$lim
for t in $TS; do
  split -n r/4 -d $C/p$t.txt $L/sh_t${t}_
  S=$(date +%s)
  for f in $L/sh_t${t}_0?; do $B/mc_lim $k $t 163 1 0 10000 20 < $f > $f.out 2>&1 & done; wait
  echo "t=$t $(( $(date +%s)-S ))s hard=$(cat $L/sh_t${t}_0?.out | grep -c '^hard') sol=$(cat $L/sh_t${t}_0?.out | grep -c '^solution') $(grep -h excluded $L/sh_t${t}_0?.out | tr '\n' ' ')" >> $L/summary.txt
done
echo done >> $L/summary.txt
