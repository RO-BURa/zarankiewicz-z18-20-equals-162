#!/bin/bash
# replaces the tail of chain8: t9 aggregate+repass as soon as the t9 sweep ends (in parallel with the t8 repass), then 1800 s passes
S=/tmp/zk/scripts; L=/tmp/zk/logs/k3a2
for p in 5798 5799 5800 5801; do while kill -0 $p 2>/dev/null; do sleep 30; done; done
cat $L/sh_t9_0?.out | grep -a '^hard' > $L/hard_t9.txt
echo "t=9 cat=n9_64.txt hard=$(wc -l < $L/hard_t9.txt) sol=$(cat $L/sh_t9_0?.out | grep -ac '^solution') $(grep -ah excluded $L/sh_t9_0?.out | tr '\n' ' ')" >> $L/summary.txt
$S/repass.sh 3 2 0 10000 k3a2 60 9
cp $L/hard2_t9.txt $L/hard_t9b.txt; [ -s $L/hard_t9b.txt ] && $S/repass.sh 3 2 0 10000 k3a2 1800 9b
while kill -0 10155 2>/dev/null; do sleep 30; done
cp $L/hard2_t8.txt $L/hard_t8b.txt; [ -s $L/hard_t8b.txt ] && $S/repass.sh 3 2 0 10000 k3a2 1800 8b
echo c10-done > /tmp/zk/logs/chain10.done
