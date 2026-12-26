#!/bin/bash
# usage: repass.sh k alpha qmin qmax tag limit t... : rerun hard projections with a longer C++ limit; residual -> hard2_t$t.txt
k=$1; a=$2; qmin=$3; qmax=$4; tag=$5; lim=$6; shift 6; L=/tmp/zk/logs/$tag
for t in "$@"; do
  cut -c6- $L/hard_t$t.txt > $L/re_t$t.in
  split -n r/4 -d $L/re_t$t.in $L/re_t${t}_
  for f in $L/re_t${t}_0?; do MC_LIMIT=$lim /tmp/zk/bin/mc_lim $k $t 163 $a $qmin $qmax 20 < $f > $f.out 2>&1 & done; wait
  cat $L/re_t${t}_0?.out | grep '^hard' > $L/hard2_t$t.txt
  echo "t=$t lim=$lim in=$(wc -l < $L/re_t$t.in) residual=$(wc -l < $L/hard2_t$t.txt) sol=$(cat $L/re_t${t}_0?.out | grep -c '^solution') $(grep -h excluded $L/re_t${t}_0?.out | tr '\n' ' ')" >> $L/repass.txt
done
