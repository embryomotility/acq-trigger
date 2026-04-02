import socket
import subprocess
import threading
import argparse


class TCPServer:
    def __init__(self, port, handler):
        self.port = port
        self.handler = handler

    def _handle_connection(self, conn, addr):
        client_ip, client_port = addr
        with conn:
            data = conn.recv(65536)

        try:
            subprocess.run(
                [self.handler, client_ip, str(client_port)],
                input=data,
                check=True,
            )
        except subprocess.CalledProcessError as e:
            print(f"Handler exited with code {e.returncode} for {client_ip}:{client_port}")
        except FileNotFoundError:
            print(f"Handler binary not found: {self.handler}")

    def serve_forever(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("", self.port))
            srv.listen()
            print(f"Listening on port {self.port}, handler: {self.handler}")
            while True:
                conn, addr = srv.accept()
                t = threading.Thread(
                    target=self._handle_connection, args=(conn, addr), daemon=True
                )
                t.start()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="acq-trigger TCP daemon — listens for acquisition-complete signals and invokes a handler binary"
    )
    parser.add_argument("--port", type=int, default=9000, help="Port to listen on (default: 9000)")
    parser.add_argument("--handler", required=True, help="Path to the external handler binary")
    args = parser.parse_args()

    server = TCPServer(port=args.port, handler=args.handler)
    server.serve_forever()
