
import json
import socket
import threading

from urllib.parse import urlsplit, parse_qs

from .alert_manager import AlertManager
from .device_registry import DeviceRegistry
from .http_handler import (
    HTTPError,
    read_http_request,
    send_json_response
)


class HTTPServer:

    def __init__(self, host="0.0.0.0", port=8081):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False

        # Shared components used by all client connections.
        self.device_registry = DeviceRegistry()
        self.alert_manager = AlertManager()

    def start(self):

        self.server_socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        self.server_socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(10)

        self.running = True

        print(f"AlertNet server running on {self.host}:{self.port}")
        print("Waiting for client connections...")

        try:
            while self.running:

                connection, address = self.server_socket.accept()

                print(f"Connected: {address}")

                thread = threading.Thread(
                    target=self.handle_client,
                    args=(connection,),
                    daemon=True
                )

                thread.start()

        except OSError:
            if self.running:
                raise

        except KeyboardInterrupt:
            print("\nShutdown requested.")

        finally:
            self.stop()

    def handle_client(self, connection):

        try:
            connection.settimeout(5)

            method, path, version, headers, body = (
                read_http_request(connection)
            )

            print(f"Request: {method} {path}")

            self.route_request(
                connection,
                method,
                path,
                headers,
                body
            )

        except HTTPError as error:

            try:
                send_json_response(
                    connection,
                    error.status_code,
                    {"error": error.message}
                )
            except OSError:
                pass

        except (OSError, TimeoutError):
            print("Client connection error or timeout.")

        except Exception as error:
            print(f"Unexpected server error: {error}")

            try:
                send_json_response(
                    connection,
                    500,
                    {"error": "Internal server error"}
                )
            except OSError:
                pass

        finally:
            connection.close()

    def read_json_body(self, headers, body):
        """Validate and decode a JSON request body."""

        if "content-length" not in headers:
            raise HTTPError(411, "Content-Length is required")

        content_type = headers.get(
            "content-type", ""
        ).split(";", 1)[0].strip().lower()

        if content_type != "application/json":
            raise HTTPError(415, "Content-Type must be application/json")

        try:
            data = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise HTTPError(400, "Invalid JSON request body")

        if not isinstance(data, dict):
            raise HTTPError(400, "JSON body must be an object")

        return data

    def route_request(
        self,
        connection,
        method,
        path,
        headers,
        body
    ):

        parsed_url = urlsplit(path)
        route = parsed_url.path

        # GET /status
        if method == "GET" and route == "/status":

            send_json_response(
                connection,
                200,
                {
                    "server": "AlertNet",
                    "status": "running",
                    "registered_devices": (
                        self.device_registry.get_device_count()
                    )
                }
            )
            return

        # POST /register
        if method == "POST" and route == "/register":

            data = self.read_json_body(headers, body)

            result = self.device_registry.register_device(
                data.get("device_id"),
                data.get("role")
            )

            if not result["success"]:
                send_json_response(connection, 400, result)
                return

            send_json_response(connection, 201, result)
            return

        # POST /alerts
        if method == "POST" and route == "/alerts":

            data = self.read_json_body(headers, body)

            device_id = data.get("device_id")
            device = self.device_registry.get_device(device_id)

            if device is None or device["role"] != "MONITOR":
                send_json_response(
                    connection,
                    403,
                    {"error": "Only registered monitoring devices can submit alerts"}
                )
                return

            result = self.alert_manager.create_alert(
                device_id=device_id,
                alarm_type=data.get("alarm_type"),
                confidence=data.get("confidence"),
                timestamp=data.get("timestamp")
            )

            if not result["success"]:
                send_json_response(connection, 400, result)
                return

            send_json_response(connection, 201, result)
            return

        # GET /events?after=0
        if method == "GET" and route == "/events":

            query = parse_qs(parsed_url.query)

            try:
                after_event_id = int(
                    query.get("after", ["0"])[0]
                )
            except (ValueError, TypeError):
                raise HTTPError(400, "Invalid event cursor")

            result = self.alert_manager.get_events(
                after_event_id
            )

            if not result["success"]:
                send_json_response(connection, 400, result)
                return

            send_json_response(connection, 200, result)
            return

        # POST /alerts/acknowledge
        if method == "POST" and route == "/alerts/acknowledge":

            data = self.read_json_body(headers, body)

            device_id = data.get("device_id")
            device = self.device_registry.get_device(device_id)

            if device is None or device["role"] != "RECEIVER":
                send_json_response(
                    connection,
                    403,
                    {"error": "Only registered receiver devices can acknowledge alerts"}
                )
                return

            result = self.alert_manager.acknowledge_alert(
                data.get("alert_id"),
                device_id
            )

            if not result["success"]:
                send_json_response(connection, 400, result)
                return

            send_json_response(connection, 200, result)
            return

        # POST /alerts/resolve
        if method == "POST" and route == "/alerts/resolve":

            data = self.read_json_body(headers, body)

            device_id = data.get("device_id")
            device = self.device_registry.get_device(device_id)

            if device is None or device["role"] != "RECEIVER":
                send_json_response(
                    connection,
                    403,
                    {"error": "Only registered receiver devices can resolve alerts"}
                )
                return

            result = self.alert_manager.resolve_alert(
                data.get("alert_id"),
                device_id
            )

            if not result["success"]:
                send_json_response(connection, 400, result)
                return

            send_json_response(connection, 200, result)
            return

        # Unknown endpoint or unsupported method.
        send_json_response(
            connection,
            404,
            {"error": "Endpoint not found"}
        )

    def stop(self):

        self.running = False

        if self.server_socket:
            self.server_socket.close()
            self.server_socket = None

        print("AlertNet server stopped.")


if __name__ == "__main__":

    server = HTTPServer()
    server.start()
