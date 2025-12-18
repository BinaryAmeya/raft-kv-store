import subprocess
import time
import json

NODES = [1, 2, 3]

def start_node(node_id):
    return subprocess.Popen(
        ["python", "src/node/raft_node.py", str(node_id)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

def run_client(cmd):
    result = subprocess.run(
        ["python", "src/client/client.py"],
        input=cmd,
        text=True,
        capture_output=True
    )
    return result.stdout

processes = []

for n in NODES:
    print(f"Starting node {n}...")
    p = start_node(n)
    processes.append(p)
    time.sleep(1)

print("\nSending SET command through client...\n")
time.sleep(2)

print(run_client("SET fruit apple\nEXIT\n"))

print("\nReading same key on other nodes (manually verify logs)\n")

time.sleep(5)

print("\nStopping processes…")

for p in processes:
    p.kill()
