import socket
import json

class network_client:
    def __init__(self, host="127.0.0.1", port=5050):
        self.host = host
        self.port = port

    def send_request(self, payload):
        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect((self.host, self.port))
            client.send(json.dumps(payload).encode("utf-8"))
            reply = client.recv(4096).decode("utf-8")
            client.close()
            return json.loads(reply)
        except Exception as e:
            return {"status": "error", "message": f"network error: {e}"}