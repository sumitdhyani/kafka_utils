./bin/kafka-broker-api-versions.sh --bootstrap-server node_1:9092,node_2:9092,node_3:9092 | grep -i id | awk '{print $1}'
