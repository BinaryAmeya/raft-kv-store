import time
import random
import os
import json
import threading
from queue import Queue
from network import send_rpc, start_server


class RaftNode:

    SNAPSHOT_THRESHOLD = 50   # higher now due to batching

    def __init__(self,node_id):

        self.id=node_id
        self.host="127.0.0.1"
        self.port=6000+node_id

        self.state="FOLLOWER"
        self.term=0
        self.voted_for=None
        self.leader_id=None

        self.last_heartbeat=time.time()
        self.timeout=random.uniform(3,5)

        self.snapshot_file=f"snapshot_{self.id}.json"
        self.wal_file=f"wal_{self.id}.log"
        self.peers_file="peers.json"

        self.storage=self.load_snapshot()
        self.log=self.load_wal()
        self.commit_index=len(self.log)-1

        self.peers=self.load_peers()

        # 🔥 batching queue
        self.write_queue = Queue()

        start_server(self.host,self.port,self.rpc_handler)
        print(f"[Node {self.id}] listening on {self.port}")

        # background batching thread
        t = threading.Thread(target=self.batch_replicator, daemon=True)
        t.start()

    # ============================
    # persistence
    # ============================

    def load_snapshot(self):
        if os.path.exists(self.snapshot_file):
            try:
                with open(self.snapshot_file) as f:
                    return json.load(f)
            except:
                pass
        return {}

    def save_snapshot(self):
        with open(self.snapshot_file,"w") as f:
            json.dump(self.storage,f)
        open(self.wal_file,"w").close()

    def load_wal(self):
        log=[]
        if not os.path.exists(self.wal_file):
            return log
        with open(self.wal_file) as f:
            for line in f:
                idx,term,key,val=line.strip().split(" ")
                log.append((key,val,int(idx),int(term)))
        for key,val,_,_ in log:
            self.storage[key]=val
        return log

    def append_wal(self,key,val,idx,term):
        with open(self.wal_file,"a") as f:
            f.write(f"{idx} {term} {key} {val}\n")
            f.flush()
            os.fsync(f.fileno())

    def load_peers(self):
        if os.path.exists(self.peers_file):
            with open(self.peers_file) as f:
                return json.load(f)
        return [
            ("127.0.0.1",6001),
            ("127.0.0.1",6002),
            ("127.0.0.1",6003)
        ]

    # ============================
    # main loop
    # ============================

    def start(self):
        while True:
            time.sleep(0.2)

            if self.state!="LEADER":
                if time.time()-self.last_heartbeat > self.timeout:
                    self.start_election()

            if self.state=="LEADER":
                self.send_heartbeats()

    # ============================
    # election
    # ============================

    def start_election(self):
        self.state="CANDIDATE"
        self.term+=1
        self.voted_for=self.id
        votes=1
        print(f"[Node {self.id}] election term {self.term}")

        for h,p in self.peers:
            if p==self.port: continue
            res=send_rpc(h,p,{"type":"vote","candidate":self.id})
            if res and res.get("vote"):
                votes+=1

        if votes >= (len(self.peers)//2 + 1):
            self.state="LEADER"
            self.leader_id=self.id
            print(f"[Node {self.id}] LEADER elected")

        self.last_heartbeat=time.time()
        self.timeout=random.uniform(3,5)

    # ============================
    # batching replication thread
    # ============================

    def batch_replicator(self):

        while True:

            if self.state!="LEADER":
                time.sleep(0.1)
                continue

            batch=[]

            # collect up to 10 queued writes or timeout
            try:
                for _ in range(10):
                    kv=self.write_queue.get(timeout=0.15)
                    batch.append(kv)
            except:
                pass

            if not batch:
                continue

            # process batch
            entries=[]
            for key,val in batch:
                idx=len(self.log)
                entry=(key,val,idx,self.term)
                self.log.append(entry)
                self.append_wal(key,val,idx,self.term)
                entries.append(entry)

            # send batch replication RPC
            acks=1
            for h,p in self.peers:
                if p==self.port: continue
                res=send_rpc(h,p,{"type":"batch_append","entries":entries})
                if res and res.get("ok"):
                    acks+=1

            if acks >= (len(self.peers)//2 + 1):
                # apply commits
                for k,v,idx,_ in entries:
                    self.commit_index=idx
                    self.storage[k]=v

                # snapshot if log large
                if len(self.log)>=self.SNAPSHOT_THRESHOLD:
                    self.save_snapshot()
                    self.log=[]
                    self.commit_index=-1

    # ============================
    # heartbeat
    # ============================

    def send_heartbeats(self):
        for h,p in self.peers:
            if p==self.port: continue
            send_rpc(h,p,{"type":"heartbeat","leader":self.id})
        print(f"[Node {self.id}] ♥ heartbeat")
        time.sleep(0.8)

    # ============================
    # RPC handling
    # ============================

    def rpc_handler(self,msg):

        if msg["type"]=="heartbeat":
            self.state="FOLLOWER"
            self.leader_id=msg["leader"]
            self.last_heartbeat=time.time()
            return {"ack":True}

        if msg["type"]=="vote":
            if self.voted_for is None:
                self.voted_for=msg["candidate"]
                return {"vote":True}
            return {"vote":False}

        if msg["type"]=="set":
            if self.state!="LEADER":
                return {"redirect":True,"leader_port":6000+self.leader_id}

            # enqueue write - async return
            self.write_queue.put(msg["kv"])
            return {"ok":True}

        if msg["type"]=="get":
            if self.state!="LEADER":
                return {"redirect":True,"leader_port":6000+self.leader_id}
            return {"value":self.storage.get(msg["key"])}

        # follower receives batch append
        if msg["type"]=="batch_append":
            for ent in msg["entries"]:
                k,v,idx,term=ent
                self.append_wal(k,v,idx,term)
                self.log.append(ent)
                self.storage[k]=v
            return {"ok":True}

        return {"err":"unknown"}


if __name__=="__main__":
    import sys
    RaftNode(int(sys.argv[1])).start()
