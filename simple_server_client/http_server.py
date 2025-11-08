import sys
import socket 
import os
from urllib.parse import unquote
from MultiConnection.log_config import setup_logger# logger
HOST = '0.0.0.0'
BACKLOG = 5
RECV_BUFSIZE = 1024
# logger =  setup_# logger(__name__)
def read_http_request(conn):
    """
    reading till end of http header 
    or while connection is not closed
    returns bytes or maybe empty if no request
    """
    data = b''

    while True:
        input = conn.recv(RECV_BUFSIZE)
        if not input:
            break
        data += input
        #Also may end if headers end is reached
        if(b'\r\n\r\n') in data:
            break
    # logger.info("data is fully read")
    return data
def format_and_send_response(conn , status_line , headers , body):
    """"
    Compose HTTP response and send via connection
    """
    headers['Content-Length'] = str(len(body))
    headers['Connection'] = 'close'
    headers_lines = ''.join(f"{k} :{v}\r\n" for k,v in headers.items())
    response_head = status_line + headers_lines + '\r\n'
    #Body is already bytes
    conn.sendall(response_head.encode('utf-8')+body)
def safe_filepath_from_path(path):
    """
    Convert Url path to safe localfile name.
    -  Unquote percent-encoding
    -  Remove leading '/'
    -  Reject any path with '..' to avoid directory transversal 
    - If path is "" or "/" return index.html (Common Behaviour)
    """
    if '?' in path:
        path = path.split('?',1)[0]
    if '#' in path:
        path = path.split('#',1)[0]
    # %20 = ' ' space so this below will do that
    path = unquote(path)

    if path.startswith('/'):
        path = path[1:]
    if path == '':
        path = 'index.html'
 
    #So that we will not be able to go backards
    if '..' in path or path.startswith('/') or path.startswith('\\'):
        return None
    
    # helps to travel present directory and also its folder if any
    return os.path.join(os.getcwd() , path)
def build_response_for_path(filepath):
    """"
    determine status and body for the given absolute filepath.
    return tuple(status_line , header , body_bytes)
    """

    if filepath is None:
        body = b"<h1>403 Forbidden</h1>"
        return "HTTP/1.1 403 Forbidden\r\n" , {"Content-Type":"text/html"} , body
    if not os.path.exists(filepath) or not os.path.isfile(filepath):
        body = b"<h1>404 Not Found</h1>"
        return "HTTP/1.1 404 Not Found\r\n", {"Content-Type": "text/html"}, body
    
    #also make sure file is in current working directory
    #extra safety
    cwd = os.path.abspath(os.getcwd())
    real = os.path.abspath(filepath)
    if not real.startswith(cwd + os.sep) and real != cwd:
        body = b"<h1>403 Forbidden</h1>"
        return "HTTP/1.1 403 Forbidden\r\n", {"Content-Type": "text/html"}, body

    _, ext = os.path.splitext(real)
    ext = ext.lower()
    if ext not in ('.html', '.htm'):
        # file exists but not allowed
        body = b"<h1>403 Forbidden</h1>"
        return "HTTP/1.1 403 Forbidden\r\n", {"Content-Type": "text/html"}, body

    # OK: read file as bytes and serve
    try:
        with open(real, 'rb') as f:
            body = f.read()
        return "HTTP/1.1 200 OK\r\n", {"Content-Type": "text/html"}, body
    except Exception:
        body = b"<h1>500 Internal Server Error</h1>"
        return "HTTP/1.1 500 Internal Server Error\r\n", {"Content-Type": "text/html"}, body
def handle_connection(conn , addr):
    try:
        request_bytes = read_http_request(conn)
        if not request_bytes:
            # logger.debug("No request")
            return
        try:
            request_text = request_bytes.decode('utf-8', errors = 'replace')
        except Exception as e:
            # logger.error(e)
            request_text = ''
        
        first_line = request_text.split('\r\n', 1)[0] 
        parts = first_line.split()

        if len(parts) < 3:
            status , headers , body = "HTTP/1.1 400 BAD REQUEST\r\n" , {"Content-Type":"text/html"} , b"<h1> 400 Bad Request</h1>"
            format_and_send_response(conn,status , headers , body)
            return
        
        method , path , version = parts[0] , parts[1] , parts[2]

        if method.upper() != 'GET' :
            status , headers , body = "HTTP/1.1 405 METHOD NOT ALLOWED\r\n" , {"Content-Type":"text/html"} , b"<h1>only get method is allowed</h1>"
            format_and_send_response(conn,status , headers , body)
            return 

        filepath = safe_filepath_from_path(path) 
        status_line , headers , body = build_response_for_path(filepath)
        format_and_send_response(conn , status_line , headers , body)

    finally:
        try:
            # closes send and recieve in both directions
            #Helps to avoid half-close connections
            conn.shutdown(socket.SHUT_RDWR)
            # logger.info("socket is closed")
        except Exception:
            # logger.error("problem in closing the socket")
            pass
        #socekt handle is destroyed
        conn.close()
def run_server(port):
    with socket.socket(socket.AF_INET , socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET , socket.SO_REUSEADDR , 1)
        s.bind((HOST , port))
        s.listen(BACKLOG)
        # logger.debug(f"Server started listening on ${HOST}- ${port}")
        try:
            while True:
                conn , addr = s.accept()
                # logger.debug("Accedpted connection From ",addr)
                handle_connection(conn , addr)
        except KeyboardInterrupt:
            # logger.info("Shuting down server gracefully")
            sys.exit(1)
        except Exception as e:
            # logger.error("Server Error",e)
            print("hello")
def main():
    if(len(sys.argv) != 2):
        # logger.debug("format python3 script.py port_number")
        sys.exit(1)
    try:
        port = int(sys.argv[1])
        if port < 1024 or port > 65535:
            raise ValueError()
    except ValueError:
        # logger.debug("Port must be in range 1024-65535")
        sys.exit(1)
    
    run_server(port)
if __name__ == "__main__":
    main()

