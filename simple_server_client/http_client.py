#1. importing important libraries

import socket 
import re
import sys

MAX_REDIRECTS = 10

def parse_url(url):
    #  Check prefix
    if not url.startswith("http://"):
        print("Error: Only http:// URLs are allowed.", file=sys.stderr)
        sys.exit(1)

    #  Remove the 'http://' part
    url = url[len("http://"):]

    # Regex pattern for host, optional port, and optional path
    pattern = r"^(?P<host>[^:/]+)(:(?P<port>\d+))?(?P<path>/.*)?$"
    match = re.match(pattern, url)

    if not match:
        print("Error: Invalid URL format", file=sys.stderr)
        sys.exit(1)

    #  Extract components
    host = match.group("host")
    port = int(match.group("port")) if match.group("port") else 80
    path = match.group("path") if match.group("path") else "/"

    return host, port, path
def send_request(host , port_number , path):
  # create and connect to socket
  client_socket = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
  # AF_NET -> tells socket will restrained to use ipv4 and ignore all
  # rest records AAAA 
  #whether the hostname having these also in dns look up 
  # SOCK_STREAM -> stream socket using tcp
  # these are by default
  try :
    print(host)
    print(port_number)
    client_socket.connect((host,port_number))
  except Exception as e:
    print(f"Error while connecting to Socket {host}:{port_number} - {e}" , file = sys.stderr)
    sys.exit(1)
  
  #connection is established 
  #create a GET request

  request = f"GET {path} HTTP/1.0\r\nHOST: {host}\r\nConnection: close\r\n\r\n"
  client_socket.sendall(request.encode()) #we have to convert it to bytes before sending 

  #recieve Response
  response = b"" #byte string

  while True: 
    data = client_socket.recv(4096)
    if not data:
      break
    response+=data
  client_socket.close()
  return response

def handle_response(response , redirect_count):
  if (redirect_count) > MAX_REDIRECTS:
    print("More than 10 redirects", file = sys.stderr)
    sys.exit(1)
  try:
    # this is used in HTTP/1.x versions only for getting the headers
    # but in market we have also HTTP2 / HTTP3 they are binary protocols that use a different, more efficient framing layer.
    # we also have HPACK / QPACK compression 
    header_data , body_data = response.split(b"\r\n\r\n" , 1)
  except ValueError:
    print("Error: Invalid HTTP response format ",file=sys.stderr)
    sys.exit(1)
  
  headers = header_data.decode(errors = "ignore").split("\r\n")
  status_line = headers[0]

  #Parse Status
  match = re.match(r"HTTP/\d\.\d\s+(\d+)" , status_line)
  if not match :
    print("Error could not parse the HTTP status")
    sys.exit(1)
  status_code  = int(match.group(1))

  #Extracting the headers in dict
  headers_dict = {}
  for h in headers[1:]:
    if ':'in h:
      k,v = h.split(':',1)
      headers_dict[k.strip().lower()]= v.strip().lower()
  
  #Handling the Redirects (301 / 302)
  if status_code in (301 , 302):
    if 'location' not in headers_dict:
      print("Error: Redirect without Location header." , file = sys.stderr)
      sys.exit(1)
    new_url = headers_dict['location']
    print(f"Redirected to: {new_url}" , file = sys.stderr)

    if new_url.startswith("https://"):
      print("Not compatible Url - https:// ")
      sys.exit(1)
    return fetch(new_url , redirect_count+1)
  
  #Handling urls with status code 400 >=
  if status_code >= 400:
    print(body_data.decode(errors="ignore"))
    sys.exit(1)
  
  #Content-Type Checks(allow only text/html)
  content_type = headers_dict.get("content-type","")
  if not content_type.startswith("text/html"):
    print("Error: non text/html document" , file= sys.stderr)
    sys.exit(1)
  
  #success
  print(body_data.decode(errors="ignore"))
  sys.exit(0)

def fetch(url , redirect_count=0):
  host , port_number , path = parse_url(url)
  response = send_request(host, port_number, path)
  handle_response(response , redirect_count)

if __name__ == "__main__":
    input_url = sys.argv[1]
    fetch(input_url)


