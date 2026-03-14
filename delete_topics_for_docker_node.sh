cd /home/admin/code/binanceWeb
docker compose down
cd /home/admin/setups/kafka_2.13-3.5.0
grep 'node\.id' config/kraft/server.properties | sed 's/.*=//g' | awk '{cmd="./list_topics.sh | grep node_"$1; system(cmd)}' | awk '{cmd="./delete_topic.sh "$1; print cmd; system(cmd)}'
