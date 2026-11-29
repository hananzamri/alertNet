
import socket
import threading
import json


class HTTPServer:

    def __init__(self, host="0.0.0.0", port=8081):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False

    def start(self):
        """Start the TCP server."""

        self.server_socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        # Allow the port to be reused after restarting the server.
        self.server_socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)

        self.running = True

        print(f"AlertNet server running on {self.host}:{self.port}")
        print("Waiting for client connections...")

        try:
            while self.running:
                connection, address = self.server_socket.accept()

                print(f"Connection received from {address}")

                # Handle each client in a separate thread.
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(connection,),
                    daemon=True
                )

                client_thread.start()

        except OSError:
            if self.running:
                raise

        finally:
            self.stop()

    def handle_client(self, connection):
        """Receive an HTTP request and send an HTTP response."""

        try:
            connection.settimeout(5)

            request_data = b""

            # Read until the end of the HTTP headers.
            while b"\r\n\r\n" not in request_data:
                chunk = connection.recv(4096)

                if not chunk:
                    return

                request_data += chunk

                if len(request_data) > 65536:
                    return

            header_data, body_data = request_data.split(
                b"\r\n\r\n", 1
            )

            headers = header_data.decode("iso-8859-1").split("\r\n")

            request_line = headers[0]
            method, path, version = request_line.split(" ", 2)

            print(f"Request: {method} {path} {version}")

            # Read the complete request body if Content-Length exists.
            content_length = 0

            for header in headers[1:]:
                if header.lower().startswith("content-length:"):
                    content_length = int(header.split(":", 1)[1].strip())

            if content_length < 0 or content_length > 1_000_000:
                self.send_response(connection, 400, {"error": "Invalid body length"})
                return

            while len(body_data) < content_length:
                chunk = connection.recv(4096)

                if not chunk:
                    return

                body_data += chunk

            # First endpoint: GET /status
            if method == "GET" and path == "/status":

                response = {
                    "server": "AlertNet",
                    "status": "running",
                    "message": "Server is working correctly"
                }

                self.send_response(connection, 200, response)

            else:
                self.send_response(
                    connection,
                    404,
                    {"error": "Endpoint not found"}
                )

        except (ValueError, UnicodeDecodeError):
            self.send_response(
                connection,
                400,
                {"error": "Invalid HTTP request"}
            )

        except (OSError, TimeoutError):
            print("Client connection error or timeout.")

        finally:
            connection.close()

    def send_response(self, connection, status_code, data):
        """Send an HTTP/1.1 JSON response."""

        status_messages = {
            200: "OK",
            400: "Bad Request",
            404: "Not Found",
            500: "Internal Server Error"
        }

        body = json.dumps(data).encode("utf-8")

        response_headers = (
            f"HTTP/1.1 {status_code} "
            f"{status_messages.get(status_code, 'Unknown')}\r\n"
            "Content-Type: application/json\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n"
            "\r\n"
        ).encode("utf-8")

        connection.sendall(response_headers + body)

    def stop(self):
        """Stop the server."""

        self.running = False

        if self.server_socket:
            self.server_socket.close()

        print("AlertNet server stopped.")


if __name__ == "__main__":
    server = HTTPServer()
    server.start()
