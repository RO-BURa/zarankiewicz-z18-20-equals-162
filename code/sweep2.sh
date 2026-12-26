#!/bin/bash
# usage: sweep2.sh k alpha qmin qmax tag t:catalogue ...
k=$1; a=$2; qmin=$3; qmax=$4; tag=$5; shift 5; B=/tmp/zk/bin; C=/tmp/zk/cat; L=/tmp/zk/logs/$tag; mkdir -p $L
export MC_LIMIT=${MC_LIMIT:-1}
for pair in "$@"; do
  t=${pair%%:*}; cat=${pair#*:}
  split -n r/4 -d $C/$cat $L/sh_t${t}_
  S=$(date +%s)
  for f in $L/sh_t${t}_0?; do $B/mc_lim $k $t 163 $a $qmin $qmax 20 < $f > $f.out 2>&1 & done; wait
  cat $L/sh_t${t}_0?.out | grep '^hard' > $L/hard_t$t.txt
  echo "t=$t cat=$cat $(( $(date +%s)-S ))s hard=$(wc -l < $L/hard_t$t.txt) sol=$(cat $L/sh_t${t}_0?.out | grep -c '^solution') $(grep -h excluded $L/sh_t${t}_0?.out | tr '\n' ' ')" >> $L/summary.txt
done
echo done >> $L/summary.txt
