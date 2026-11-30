
import json


class HTTPError(Exception):
    """Represents an HTTP request parsing error."""

    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


def read_http_request(connection):
    """
    Read and parse one HTTP/1.1 request.

    Returns:
        method, path, version, headers, body
    """

    request_data = b""
    max_header_size = 65536
    max_body_size = 1_000_000

    # 1. Read until the HTTP header terminator.
    while b"\r\n\r\n" not in request_data:
        chunk = connection.recv(4096)

        if not chunk:
            raise HTTPError(400, "Incomplete HTTP headers")

        request_data += chunk

        if len(request_data) > max_header_size:
            raise HTTPError(400, "HTTP headers too large")

    header_data, body_data = request_data.split(
        b"\r\n\r\n", 1
    )

    try:
        header_lines = header_data.decode(
            "iso-8859-1"
        ).split("\r\n")
    except UnicodeDecodeError:
        raise HTTPError(400, "Invalid HTTP headers")

    # 2. Parse the request line.
    request_line = header_lines[0].split()

    if len(request_line) != 3:
        raise HTTPError(400, "Invalid HTTP request line")

    method, path, version = request_line

    if version != "HTTP/1.1":
        raise HTTPError(400, "Only HTTP/1.1 is supported")

    # 3. Parse HTTP headers.
    headers = {}

    for line in header_lines[1:]:
        if not line or line[0] in (" ", "\t") or ":" not in line:
            raise HTTPError(400, "Invalid HTTP header")

        name, value = line.split(":", 1)
        name = name.strip().lower()
        value = value.strip()

        if not name:
            raise HTTPError(400, "Empty HTTP header name")

        if name in headers:
            raise HTTPError(400, "Duplicate HTTP header")

        headers[name] = value

    if "host" not in headers:
        raise HTTPError(400, "Missing Host header")

    # This initial server does not implement chunked requests.
    if "transfer-encoding" in headers:
        raise HTTPError(400, "Transfer-Encoding is not supported")

    # 4. Determine the expected request body length.
    content_length = headers.get("content-length", "0")

    try:
        content_length = int(content_length)
    except ValueError:
        raise HTTPError(400, "Invalid Content-Length")

    if content_length < 0 or content_length > max_body_size:
        raise HTTPError(400, "Request body size is invalid")

    # 5. Read the complete body.
    if len(body_data) > content_length:
        raise HTTPError(400, "Unexpected extra request data")

    while len(body_data) < content_length:
        chunk = connection.recv(4096)

        if not chunk:
            raise HTTPError(400, "Incomplete request body")

        body_data += chunk

    return method, path, version, headers, body_data


def send_json_response(connection, status_code, data):
    """Send an HTTP/1.1 JSON response."""

    status_messages = {
        200: "OK",
        201: "Created",
        400: "Bad Request",
        403: "Forbidden",
        404: "Not Found",
        405: "Method Not Allowed",
        411: "Length Required",
        413: "Content Too Large",
        415: "Unsupported Media Type",
        500: "Internal Server Error"
    }

    body = json.dumps(data).encode("utf-8")

    status_message = status_messages.get(
        status_code,
        "Unknown"
    )

    headers = (
        f"HTTP/1.1 {status_code} {status_message}\r\n"
        "Content-Type: application/json; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("utf-8")

    connection.sendall(headers + body)
