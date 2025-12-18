import json
import socket

leader_port = 6001

def send(port,msg):
    try:
        sock=socket.socket()
        sock.connect(("127.0.0.1",port))
        sock.send(json.dumps(msg).encode())
        data=sock.recv(4096).decode()
        sock.close()
        return json.loads(data)
    except:
        return None

def retry(msg):
    global leader_port

    for i in range(3):
        res=send(leader_port,msg)

        if res and res.get("ok"):
            return res

        if res and res.get("reason")=="redirect":
            leader_port=res["leader_port"]
            continue

        leader_port = 6001+(i%3)

    return {"ok":False,"reason":"unreachable"}


def client_loop():

    while True:
        cmd=input(">> ").split()

        if cmd[0].upper()=="EXIT":
            break

        if cmd[0]=="SET":
            res=retry({"type":"set","kv":(cmd[1],cmd[2])})
            print(res)

        if cmd[0].upper()=="GET":
            res=retry({"type":"get","key":cmd[1]})
            print(res)


if __name__=="__main__":
    client_loop()
