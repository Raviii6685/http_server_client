import socket 
import sys
import json 
from urllib.parse import urlparse , parse_qs

class Server:
    def __init__(self , host = 'localhost' , port = 8080):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        self.server_socket.bind((self.host,self.port))
        self.server_socket.listen(5)
        print(f"Server is started at {self.host} - {self.port}")
    
    def start(self):
        while True:
            client_socket , client_addr = self.server_socket.accept()
            print(f"Server connected to {client_addr}")

            try:
                self.handle_client(client_socket)
            except Exception:
                print("Error handling request ", Exception)
            finally:
                client_socket.close()
        
    
    def handle_client(self , client_socket):
        request_data = client_socket.recv(1024).decode('utf-8')
        if not request_data:
            return 
        request_line = request_data.splitlines()[0]
        method , path , _ = request_line.split()

        print(f"Request {path} {method}")

        parsed_url = urlparse(path)
        endpoint = parsed_url.path
        queryparams = parse_qs(parsed_url.query)

        if endpoint != '/product' or not queryparams:
            self.send_response(client_socket , 404 , {"error":"give proper query and path"})
            return 
        
        operands = []
        try:
            for values in queryparams.values():
                for v in values:
                    operands.append(float(v))
        except ValueError:
            self.send_response(client_socket , 404 , {"error":"give proper query and path"})
            return
        
        result = 1.0
        for num in operands:
            result *= num

        if result == float('inf'):
            result_value = float('inf')
        elif result == float('-inf'):
            result_value = float('-inf')
        else:
            result_value = result
        
        response_body = {
            "operation":"product",
            "operands" : operands,
            "result" : result_value
        }

        self.send_response(client_socket , 200 ,response_body)

    def send_response(self, client_socket, status_code, body):
        reason = {
            200: "OK",
            400: "Bad Request",
            404: "Not Found"
        }.get(status_code, "OK")

        body_json = json.dumps(body)
        response = (
            f"HTTP/1.1 {status_code} {reason}\r\n"
            f"Content-Type: application/json\r\n"
            f"Content-Length: {len(body_json)}\r\n"
            f"Connection: close\r\n"
            f"\r\n"
            f"{body_json}"
        )

        client_socket.sendall(response.encode('utf-8'))


if __name__ == "__main__":
    server = Server()
    server.start()