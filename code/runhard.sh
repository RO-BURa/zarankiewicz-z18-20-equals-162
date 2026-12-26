#!/bin/bash
# usage: runhard.sh k alpha tag tlist...
k=$1; a=$2; tag=$3; shift 3
for t in "$@"; do
  python3 /tmp/zk/scripts/hybrid2.py $k $t /tmp/zk/logs/$tag/hard_t$t.txt --alpha $a --jobs 4 --log /tmp/zk/logs/$tag/sat_t$t.jsonl --work /tmp/zk/sat_$tag
  echo "t=$t sat done" >> /tmp/zk/logs/$tag/satsummary.txt
done
echo alldone >> /tmp/zk/logs/$tag/satsummary.txt
