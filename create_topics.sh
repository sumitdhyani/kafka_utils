cat topics_to_create.txt | while read -r topic; do ./bin/kafka-topics.sh --create --topic $topic --bootstrap-server node_1:9092,node_2:9092,node_3:9092 --replication-factor 2 --partitions 3; done
