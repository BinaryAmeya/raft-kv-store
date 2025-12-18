import socket
import json
import threading

def send_rpc(host, port, msg):
    try:
        sock = socket.socket()
        sock.connect((host, port))
        sock.send(json.dumps(msg).encode())
        resp = sock.recv(4096).decode()
        sock.close()
        if resp:
            return json.loads(resp)
        return None
    except:
        return None


def start_server(host, port, handler):
    def run():
        server = socket.socket()
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()

        print(f"[RPC] listening on {host}:{port}")

        while True:
            conn, _ = server.accept()
            data = conn.recv(4096).decode()
            if data:
                msg = json.loads(data)
                reply = handler(msg)
                conn.send(json.dumps(reply).encode())
            conn.close()

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
