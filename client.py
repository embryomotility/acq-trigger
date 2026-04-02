import socket
import argparse


class TCPClient:
    def __init__(self, host, port):
        self.host = host
        self.port = port

    def send(self, message, wait_response=False):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((self.host, self.port))
            if isinstance(message, str):
                message = message.encode()
            sock.sendall(message)
            sock.shutdown(socket.SHUT_WR)
            if wait_response:
                chunks = []
                while True:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    chunks.append(chunk)
                return b"".join(chunks)
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="acq-trigger TCP client — sends an acquisition-complete signal to the server"
    )
    parser.add_argument("--host", default="127.0.0.1", help="Server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=9000, help="Server port (default: 9000)")
    parser.add_argument("--message", default="", help="Message to send to the server")
    args = parser.parse_args()

    client = TCPClient(host=args.host, port=args.port)
    client.send(args.message)
