
import json
import socket


class HTTPClient:

    def __init__(self, host="127.0.0.1", port=8081, timeout=5):
        self.host = host
        self.port = port
        self.timeout = timeout

    def request(self, method, path, data=None):
        """Send one HTTP/1.1 request and receive a JSON response."""

        body = b""

        headers = [
            f"{method} {path} HTTP/1.1",
            f"Host: {self.host}:{self.port}",
            "Connection: close"
        ]

        if data is not None:
            body = json.dumps(data).encode("utf-8")

            headers.append("Content-Type: application/json")
            headers.append(f"Content-Length: {len(body)}")

        else:
            headers.append("Content-Length: 0")

        request_message = (
            "\r\n".join(headers) + "\r\n\r\n"
        ).encode("utf-8") + body

        # Establish TCP connection.
        with socket.create_connection(
            (self.host, self.port),
            timeout=self.timeout
        ) as connection:

            connection.settimeout(self.timeout)

            connection.sendall(request_message)

            # Read the complete response.
            response_data = b""

            while True:
                chunk = connection.recv(4096)

                if not chunk:
                    break

                response_data += chunk

        # Separate HTTP headers and body.
        if b"\r\n\r\n" not in response_data:
            raise ConnectionError("Invalid HTTP response")

        response_headers, response_body = response_data.split(
            b"\r\n\r\n", 1
        )

        header_lines = response_headers.decode(
            "iso-8859-1"
        ).split("\r\n")

        # Parse HTTP status line.
        status_parts = header_lines[0].split(" ", 2)

        if len(status_parts) < 2:
            raise ConnectionError("Invalid HTTP status line")

        status_code = int(status_parts[1])

        # Parse response headers.
        parsed_headers = {}

        for line in header_lines[1:]:

            if ":" in line:
                name, value = line.split(":", 1)
                parsed_headers[name.strip().lower()] = value.strip()

        # Verify response body length.
        if "content-length" in parsed_headers:

            expected_length = int(
                parsed_headers["content-length"]
            )

            if len(response_body) != expected_length:
                raise ConnectionError("Incomplete HTTP response body")

        # Decode JSON response.
        try:
            response_json = json.loads(
                response_body.decode("utf-8")
            )
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ConnectionError("Invalid JSON response")

        return {
            "status_code": status_code,
            "headers": parsed_headers,
            "data": response_json
        }

    def get(self, path):
        return self.request("GET", path)

    def post(self, path, data):
        return self.request("POST", path, data)

    def get_status(self):
        return self.get("/status")

    def register_device(self, device_id, role):
        return self.post(
            "/register",
            {
                "device_id": device_id,
                "role": role
            }
        )

    def send_alert(
        self,
        device_id,
        alarm_type,
        confidence,
        timestamp=None
    ):

        data = {
            "device_id": device_id,
            "alarm_type": alarm_type,
            "confidence": confidence
        }

        if timestamp is not None:
            data["timestamp"] = timestamp

        return self.post("/alerts", data)

    def get_events(self, after_event_id=0):
        return self.get(
            f"/events?after={after_event_id}"
        )

    def acknowledge_alert(self, alert_id, device_id):
        return self.post(
            "/alerts/acknowledge",
            {
                "alert_id": alert_id,
                "device_id": device_id
            }
        )

    def resolve_alert(self, alert_id, device_id):
        return self.post(
            "/alerts/resolve",
            {
                "alert_id": alert_id,
                "device_id": device_id
            }
        )
