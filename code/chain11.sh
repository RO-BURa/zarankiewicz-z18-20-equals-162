#!/bin/bash
# k3 t8: feed each projection that times out in the 60 s repass straight into a 1800 s (CPU) run, up to 4 at a time,
# while the 60 s repass (pid $1) is still going. Residual = 'hard' lines in t8c/out_*.
L=/tmp/zk/logs/k3a2; C=$L/t8c; touch $C/queued.txt; n=$(wc -l < $C/queued.txt)
while :; do
  alive=0; kill -0 $1 2>/dev/null && alive=1
  grep -ah '^hard' $L/re_t8_0?.out | cut -c6- | sort -u > $C/all.txt
  sort -u $C/queued.txt > $C/q.sorted
  comm -23 $C/all.txt $C/q.sorted > $C/new.txt
  while read -r line; do
    while [ $(jobs -rp | wc -l) -ge 4 ]; do sleep 5; done
    n=$((n+1)); echo "$line" >> $C/queued.txt
    echo "$line" | MC_LIMIT=1800 /tmp/zk/bin/mc_lim 3 8 163 2 0 10000 20 > $C/out_$n 2>&1 &
  done < $C/new.txt
  [ $alive = 0 ] && [ ! -s $C/new.txt ] && break
  sleep 60
done
wait
cat $C/out_* | grep -a '^hard' > $L/hard2_t8c.txt
echo "t=8c lim=1800 in=$(wc -l < $C/queued.txt) residual=$(wc -l < $L/hard2_t8c.txt) sol=$(cat $C/out_* | grep -ac '^solution') excluded_total=$(grep -ah excluded $C/out_* | awk '{s+=$2} END{print s}')" >> $L/repass.txt
echo c11-done > /tmp/zk/logs/chain11.done
