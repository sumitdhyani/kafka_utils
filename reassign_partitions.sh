#!/bin/bash

first_param=$1
shift
param_list=()
# Iterate over the remaining parameters
for param in "$@"; do
	  # Append each parameter to the array
	    param_list+=("$param")
    done
# Join the parameter list with commas
param_string=$(IFS=,; echo "${param_list[*]}")

# Print the parameter list with brackets
param_string=$(echo "[$param_string]" | sed 's/,/, /g')
#first_param=$(printf '%s\n' "$first_param" | sed -e 's/[]\/$*.^[]/\\&/g')
echo "" > reassignment.json
echo '{"version": 1,"partitions": [' >> reassignment.json
./bin/kafka-topics.sh --bootstrap-server node_1:9092,node_2:9092,node_3:9092 --describe | grep "Leader: \($first_param\|none\)" | awk -v param_string="$param_string" 'BEGIN {} {print "topic:" "\""$2"\""",partition:"$4",replicas:"param_string}' | sed 's/^/{"/g;s/:/":/g;s/,/,"/g;s/" / /g;s/$/},/g' >> reassignment.json
sed '$s/$/]}/g;s/,]}/]}/g' -i reassignment.json
#./bin/kafka-reassign-partitions.sh --bootstrap-server node_1:9092,node_2:9092,node_3:9092 --reassignment-json-file reassignment.json --execute
