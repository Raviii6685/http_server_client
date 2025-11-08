import socket
import select
from log_config import setup_logger

logger = setup_logger(__name__)

class Connection:
    def __init__(self, sock, addr):
        self.sock = sock
        self.addr = addr
        self.send_buffer = b""
        self.recv_buffer = b""
        self.state = "READ"
        logger.info(f"New Connection from {addr}")

    def fileno(self):
        """Return socket file descriptor (needed by select)."""
        return self.sock.fileno()  #  correct method name is fileno(), not file_no()

    def handle_read(self):
        """Handle data read from the client."""
        try:
            data = self.sock.recv(1024)
            if not data:
                # client closed connection
                return False  
            self.recv_buffer += data

            # check if request end reached
            if b"\r\n\r\n" in self.recv_buffer:
                self.process_request()
                self.recv_buffer = b""
            return True
        except ConnectionResetError as e:
            logger.error(f"Connection reset by {self.addr}: {e}")
            return False

    def process_request(self):
        """Parse and Process HTTP Request."""
        try:
            request_line = self.recv_buffer.decode('utf-8', errors='ignore').split("\r\n")[0]
            logger.info(f"{request_line} from {self.addr}")

            if not request_line.startswith("GET"):
                self.prepare_response(b"HTTP/1.1 400 Bad Request\r\n\r\nInvalid Request")
            else:
                body = "<h1>Server Works Fine</h1>"
                response = (
                    f"HTTP/1.1 200 OK\r\n"
                    f"Content-Type: text/html\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    f"\r\n"
                    f"{body}"
                ).encode()
                self.prepare_response(response)

        except Exception as e:
            logger.error(f"Error processing request: {e}")
            self.prepare_response(b"HTTP/1.1 500 Internal Server Error\r\n\r\nServer Error")

    def prepare_response(self, response):
        """Prepare data to be written back to the socket."""
        self.send_buffer = response
        self.state = "WRITE"

    def handle_write(self):
        """Send response to client."""
        try:
            sent = self.sock.send(self.send_buffer)
            if sent < len(self.send_buffer):
                # Not all data sent, keep remaining
                self.send_buffer = self.send_buffer[sent:]
            else:
                logger.info(f"Response sent to {self.addr}")
                self.close()
        except BrokenPipeError as e:
            logger.error(f"Broken pipe for {self.addr}: {e}")
            self.close()
        except Exception as e:
            logger.error(f"Error writing to {self.addr}: {e}")
            self.close()

    def close(self):
        """Close client connection."""
        try:
            logger.info(f"Closing connection for {self.addr}")
            self.sock.close()
        except Exception as e:
            logger.error(f"Error closing socket for {self.addr}: {e}")