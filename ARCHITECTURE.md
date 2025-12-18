# ARCHITECTURE.md  
Version: v1.0  
Author: Ameya  

-----------------------------------------------------

## 1. System Overview

Raft-KV Store is a distributed key-value store using Raft consensus.  
It provides:

- strong consistency  
- crash tolerance  
- deterministic recovery  
- single-leader replication  

Clients send requests to the leader; followers replicate logs.

-----------------------------------------------------

## 2. System Architecture (components)

Component | Purpose
--------- | -------
Client | Sends commands to leader
Node | Runs raft state machine + KV store
Log Module | Append-only replicated log buffer
Network/RPC Layer | Message passing between nodes
Storage | In-memory key-value map
Config | JSON-based cluster config

-----------------------------------------------------

## 3. Raft Node State Transitions

Follower -> Candidate -> Leader  
Leader -> Follower (if receives larger term)

-----------------------------------------------------

## 4. Request Workflow

### Write (SET key value)

Client → Leader  
Leader appends to log  
Leader sends AppendEntries RPC to followers  
Followers append log  
Followers reply success  
If majority ACKs → commit  
Leader applies to state machine  
Leader replies success to client  

### Read (GET key)

Client → Leader → reads local committed state machine  

-----------------------------------------------------

## 5. RPC API

RPC Name | Direction | Purpose
-------- | --------- | -------
AppendEntries | Leader → Followers | Replicate log + heartbeat
RequestVote | Candidate → Followers | Ask for vote
ClientRequest | Client → Leader | SET, GET, DELETE commands

Messages encoded as JSON over TCP.

-----------------------------------------------------

## 6. Commit / Apply Logic

append_to_log(entry)
send to followers
if majority_success:
    commit_index++
apply entry sequentially to state machine

-----------------------------------------------------

## 7. Failure Handling

Failure | Expected Behavior
------- | ----------------
Leader crash | followers elect new leader
Follower crash | state sync on restart
Message lost | resend heartbeat/replication
Split vote | new election attempt after timeout

Safety guarantees:
- no committed log entry lost
- log matching property maintained

-----------------------------------------------------

## 8. Cluster Configuration

config.json example:

{
 "nodes": [
   {"id":1, "port":6001},
   {"id":2, "port":6002},
   {"id":3, "port":6003}
 ]
}

-----------------------------------------------------

## 9. Local + Docker Deployment support

Deployment Method | Notes
----------------- | -----
Manual terminals | python raft_node.py id
Docker compose | cluster starts automatically
Client CLI | interactive commands

-----------------------------------------------------

## 10. Limitations + TODO (future work)

Limitation | Fix
---------- | ---
no disk persistence | write-ahead log
no snapshots | install log compaction
single node config | dynamic cluster membership
no encryption | TLS transport

-----------------------------------------------------

## 11. Google-style priorities achieved

- deterministic transitions  
- fault recovery predictable  
- separation: state machine vs consensus logic  
- majority-based commit  
- RPC module decoupled from raft logic  
- functional CLI + validation path  

-----------------------------------------------------

END OF DOCUMENT
