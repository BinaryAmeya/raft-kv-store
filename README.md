\# RaftKV – Distributed Key-Value Store  



RaftKV is a strongly consistent, fault-tolerant, replicated key-value store built using the Raft consensus algorithm.  



The system provides crash recovery, durability guarantees, and replication safety using WAL persistence, quorum acknowledgements, and snapshot-based log compaction.



---



\## ✨ Key System Guarantees  



| Property | Guarantee |

|---|---|

| Consistency | Linearizable reads/writes |

| Availability | Continues operation with N/2 + 1 nodes alive |

| Durability | WAL persistence + snapshotting |

| Fault tolerance | Leader failover + follower catch-up |

| Safety | No stale leaders after term advancement |

| Performance | Batched + pipelined replication |



---



\## 🧠 Architecture Overview  



Each node runs a Raft state machine consisting of:



\- write-ahead log (WAL)

\- snapshot storage + log compaction

\- term-based leader election

\- majority quorum replication

\- follower log catch-up via incremental or full snapshot transfer

\- health monitoring via heartbeats

\- batching pipeline to reduce network overhead



---



\## 🧪 Running the cluster  



Open three terminals and start nodes:

python src/node/raft\_node.py 1

python src/node/raft\_node.py 2

python src/node/raft\_node.py 3



Then launch the interactive client:



python src/client/client.py



\### Supported client commands  

SET key value

GET key

DEL key

EXIT



---



\## 🔍 Fault injection + recovery testing  



Run test harness:

python tests/test\_harness.py



It triggers:



\- random SET + GET commands  

\- node crashes + restarts  

\- replication correctness verification  

\- durability of committed writes after restart  



---



\## 📁 Folder Structure  



---



\## 🔧 Design Trade-offs  



| Decision | Reason |

|---|---|

| WAL sync on commit | crash-safe durability |

| snapshot threshold | log remains bounded |

| batching writes | minimize replication round trips |

| majority quorum | prevents split-brain |

| linearizable reads | ensures external consistency |



---



\## 📈 Future Work  



\- gRPC transport  

\- Jepsen-style consistency testing  

\- dynamic sharding  

\- full multi-client concurrency control  

\- metrics + dashboards  



---



\## 🔖 References  



\- Raft: In Search of an Understandable Consensus Algorithm (USENIX'14)  

\- Google Spanner + Paxos papers  



---



\## 👤 Author  



Designed as a distributed systems learning project implementing real-world consensus, durability, correctness, and fault tolerance behavior.  









