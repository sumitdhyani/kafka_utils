#!/bin/bash
broker_id=$1
./bin/kafka-topics.sh --bootstrap-server node_1:9092,node_2:9092,node_3:9092 --describe | grep "Leader: $broker_id"
