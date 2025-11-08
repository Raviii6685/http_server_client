import select
import socket
from Connection import Connection

class Server:
    def __init__(self, host="0.0.0.0", port=8080):
        self.host = host
        self.port = port
        self.accept_socket = None
        self.connections = {}

    def start(self):
        """Initialize and start the server."""
        self.accept_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.accept_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.accept_socket.bind((self.host, self.port))
        self.accept_socket.listen(5)
        self.accept_socket.setblocking(False)
        print(f"Server started on {self.host}:{self.port}")
        self.run_event_loop()

    def run_event_loop(self):
        """Main select-based event loop."""
        while True:
        
            read_list = [self.accept_socket] + [
                conn.sock for conn in self.connections.values()
                    if conn.state == "READ" and conn.sock.fileno() != -1
                        ]

            write_list = [
    conn.sock for conn in self.connections.values()
    if conn.state == "WRITE" and conn.sock.fileno() != -1
]

            #  select call blocks until one of them ready
            readable, writable, _ = select.select(read_list, write_list, [])

            for sock in readable:
                if sock is self.accept_socket:
                    self.accept_new_connection()
                else:
                    conn = self.connections.get(sock.fileno())
                    if not conn:
                        continue
                    if not conn.handle_read():
                        self.remove_connection(conn)

            for sock in writable:
                conn = self.connections.get(sock.fileno())
                if conn:
                    conn.handle_write()

    def accept_new_connection(self):
        """Accept new client and add to list."""
        client_sock, client_addr = self.accept_socket.accept()
        client_sock.setblocking(False)
        conn = Connection(client_sock, client_addr)
        self.connections[client_sock.fileno()] = conn

    def remove_connection(self, conn):
        """Cleanly remove closed connection."""
        if conn:
            conn.close()
            self.connections.pop(conn.sock.fileno(), None)


if __name__ == "__main__":
    server = Server(host="127.0.0.1", port=8080)
    server.start()