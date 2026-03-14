./list_partitions.sh | awk 'BEGIN {} {arr[$2]=$2} END {for(elem in arr) print elem}'
