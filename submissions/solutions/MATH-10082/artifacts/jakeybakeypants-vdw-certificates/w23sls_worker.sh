#!/bin/bash
# w23sls_worker.sh id slice_seconds cutoff item1 item2 ...   item = t  or  t@dir
# Cycle through the items, always resuming from the longest colouring in the item's
# directory (default best/).  Solutions found in another directory are copied to best/.
id=$1; slice=$2; cutoff=$3; shift 3
cd "$(dirname "$0")"
longest(){ ls $1/t${2}_n*.txt | sed 's/.*_n\([0-9]*\)\.txt/\1 &/' | sort -n | tail -1 | cut -d' ' -f2; }
round=0
while [ ! -e STOP ]; do
  for item in "$@"; do
    [ -e STOP ] && break
    t=${item%@*}; dir=best; [ "$item" != "$t" ] && dir=${item#*@}
    start=$(longest $dir $t)
    seed=$((id*100000 + round*100 + t))
    P_RW=$(( (round + id) % 2 * 8 )) ./w23sls $t $start $seed $cutoff $slice $dir/t${t} 2>> runs/w${id}_${item}.log
    if [ "$dir" != best ]; then
      a=$(longest $dir $t); b=$(longest best $t)
      na=$(($(wc -c < $a)-1)); nb=$(($(wc -c < $b)-1))
      [ $na -gt $nb ] && cp $a best/t${t}_n${na}.txt
    fi
  done
  round=$((round+1))
done
