# http_server_client
simple HTTP_SERVER_CLIENT 
⸻

 Python Socket-Based HTTP Server (Non-blocking + JSON API)

This project implements a lightweight HTTP server using Python sockets.
It demonstrates two major approaches:
	1.	A non-blocking select-based server supporting multiple simultaneous clients.
	2.	A simple JSON API server handling a /product endpoint for multiplication.

⸻

 Features

 1. Select-based Non-blocking HTTP Server
	•	Uses select.select() to handle multiple clients without threads.
	•	Non-blocking I/O on all sockets.
	•	Graceful error handling (connection reset, broken pipe, etc.).
	•	Simple HTTP GET request handling with static HTML response.
	•	Modular design using OOP principles (Server and Connection classes).

 2. JSON API Server (http_server3.py)
	•	Exposes endpoint:

GET /product?a=12&b=60&another=0.5


	•	Returns JSON:

{
  "operation": "product",
  "operands": [12, 60, 0.5],
  "result": 360
}


	•	Handles:
	•	Invalid endpoints → 404 Not Found
	•	Missing or invalid parameters → 400 Bad Request
	•	Floating-point overflows → "inf" or "-inf"

⸻

 How the Select-based Server Works

Flow diagram (simplified):

             +--------------------------+
             |     Start Server()       |
             +------------+-------------+
                          |
                 [accept() on main socket]
                          |
            +-------------v-------------+
            |   Add socket to read list |
            +-------------+-------------+
                          |
                  select(read, write)
                          |
      +-------------------+--------------------+
      |                                        |
+-----v-----+                          +-------v-------+
| New Client|                          | Existing Conn |
| -> accept |                          | -> handle_read |
+-----------+                          +---------------+
                                             |
                                        [process_request]
                                             |
                                        [prepare_response]
                                             |
                                        [handle_write]
                                             |
                                         [close socket]

Key Methods:
	•	Connection.handle_read() → Reads client data.
	•	Connection.process_request() → Parses and validates HTTP GET.
	•	Connection.handle_write() → Sends response back.
	•	Server.run_event_loop() → Orchestrates select-based I/O.

⸻

 Requirements
	•	Python ≥ 3.8
	•	No external libraries (only socket, select, json, logging, urllib.parse)

⸻

Running the Servers

Non-blocking HTTP Server:

python Server.py

Server starts at 127.0.0.1:8080

Visit:

http://127.0.0.1:8080

Expected output:

<h1>Server Works Fine</h1>


⸻

JSON Product API Server:

python http_server3.py

Now test with:

curl "http://localhost:8080/product?a=12&b=60&another=0.5"

Response:

{
  "operation": "product",
  "operands": [12.0, 60.0, 0.5],
  "result": 360.0
}

Invalid request example:

curl "http://localhost:8080/product?a=hello"

Response:

{"error": "give proper query and path"}


⸻

 Logging

All server activities are logged to server.log:
	•	New connections
	•	Request parsing
	•	Errors (broken pipe, reset)
	•	Connection closure

Example log snippet:

2025-11-08 21:10:34 - Connection - INFO - New Connection from ('127.0.0.1', 51732)
2025-11-08 21:10:35 - Connection - INFO - GET / HTTP/1.1 from ('127.0.0.1', 51732)
2025-11-08 21:10:35 - Connection - INFO - Closing connection for ('127.0.0.1', 51732)


⸻

Concepts Used
	•	Non-blocking I/O with select()
	•	Event-driven socket design
	•	HTTP protocol basics
	•	Logging with logging module
	•	JSON response generation using json.dumps()
	•	Query parameter parsing via urllib.parse

⸻

 Author

Ravi  — built for deep understanding of socket programming,
I/O multiplexing (select), and HTTP fundamentals in Python.

⸻
