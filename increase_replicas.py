import subprocess
import sys
import json

def run_shell(cmd: str, cwd=None, timeout=None) -> tuple[list[str], list[str], int]:
    result = subprocess.run(
        cmd,
        shell=True,                # ← yahi magic hai (pipes, &&, > sab chalta hai)
        capture_output=True,
        text=True,                 # string milega, bytes nahi
        encoding='utf-8',          # safe side (windows pe kabhi encoding issue aata hai)
        errors='replace',          # agar koi weird char aaye to crash na kare
        cwd=cwd,                   # optional: kis folder se run karna hai
        timeout=timeout,           # optional: kitne second baad kill kar dena
    )
    
    stdout_lines = result.stdout.rstrip().splitlines()
    stderr_lines = result.stderr.rstrip().splitlines()
    
    return stdout_lines, stderr_lines, result.returncode

brokers, err, code = run_shell("./list_brokers.sh | grep node_ | sed 's/.*_//g;s/:.*//g'")
#print(out)
#print(err)
#print(code)
#print(brokers)

for i in range(len(brokers)):
    brokers[i] = int(brokers[i])

cmd = r'''
./list_partitions.sh | sed 's/.*Topic/Topic/g' | sed 's/,/!/g' | \
awk '{print $1$2","$3$4","$5$6","$9$10}' | \
awk -v dq="\"" -F ':|,' '{print dq$1dq":"dq$2dq","dq$3dq":"$4","dq$5dq":"$6","dq$7dq":"dq$8dq}' | \
sed 's/^/{/g;s/$/}/g;s/!/,/g'
'''
partitions, err, code = run_shell(cmd)

for i in range(len(partitions)):
    partitions[i] = json.loads(partitions[i])


newPartitionReplicaSchemas = []
for partition in partitions:
    topic = partition["Topic"]
    part = partition["Partition"]
    isrs = [int(rep) for rep in partition["Isr"].split(",")]
    print(f"topic: {topic}, partition: {partition}, num_isrs: {len(isrs)}")
    if len(isrs) < len(brokers):
        target_isrs = []
        for i in range(len(isrs) + 1):
            target_isrs.append(brokers[i])
        newPartitionReplicaSchemas.append({"topic" : topic, "partition" : part, "replicas": target_isrs})

replica_dict = {}
replica_dict["version"] = 1
replica_dict["partitions"] = newPartitionReplicaSchemas

json_str = json.dumps(replica_dict, indent=2, ensure_ascii=False)
print(json_str)

with open("increase-rf.json", "w") as file:
    file.write(json_str)


cmd="./bin/kafka-reassign-partitions.sh --bootstrap-server node_1:9092,node_2:9092,node_3:9092 --reassignment-json-file increase-rf.json --execute Current partition replica assignment"
run_shell(cmd)

cmd="rm -f ./increase-rf.json" 
run_shell(cmd)

