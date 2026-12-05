# AlertNet
### Multi-Alarm Audio Detection and Real-Time Network Notification System

AlertNet is a network-based application that detects predefined warning sounds and distributes alerts to connected devices through a central server.

## 1. System Overview

The system consists of three main components:

- **Computer A – Monitoring Client:** Captures microphone input or analyses WAV files to detect predefined alarm sounds.
- **Computer B – Central Server:** Receives alerts, manages registered devices, stores alert information, and distributes event updates.
- **Computer C – Receiver Client:** Displays incoming alerts through a dashboard and allows users to acknowledge or resolve alerts.

AlertNet uses Python socket programming with TCP and HTTP/1.1 communication. Alert information is exchanged in JSON format.

> Note: AlertNet is an academic software prototype and is not a certified life-safety or emergency notification system.

## 2. Features

- Detection of FIRE_ALARM, SECURITY_ALARM, and GENERAL_WARNING.
- Centralized alert management.
- Monitoring and receiver device registration.
- Real-time event updates through HTTP polling.
- Receiver dashboard and alert history.
- Alert acknowledgement and resolution.
- Concurrent client connections using Python threads.
- WAV-file testing and live microphone monitoring.

## 3. System Architecture

```text
+----------------------+       HTTP/1.1 over TCP       +----------------------+
| Computer A           | ----------------------------> | Computer B           |
| Monitoring Client    |       POST /alerts            | Central Server       |
|                      |                                |                      |
| Audio Detection      |                                | Device Registry      |
| Alarm Classification |                                | Alert Manager        |
+----------------------+                                | HTTP Server          |
                                                        +----------+-----------+
                                                                   |
                                                        HTTP/1.1 over TCP
                                                        GET /events
                                                                   |
                                                        +----------v-----------+
                                                        | Computer C           |
                                                        | Receiver Client      |
                                                        |                      |
                                                        | Dashboard            |
                                                        | Alert History        |
                                                        | Acknowledge/Resolve  |
                                                        +----------------------+
```

The monitoring client processes audio locally and sends alert information to the server. The receiver periodically requests new events from the server and updates its dashboard.

Original audio recordings are not transmitted over the network.

## 4. Technologies

- Python
- TCP sockets (`socket`)
- HTTP/1.1
- JSON
- Python threading
- Tkinter
- NumPy and SciPy
- Pytest

## 5. Project Structure

```text
alertNet/
├── client/
│   ├── http_client.py
│   ├── monitor.py
│   └── receiver.py
├── detection/
│   ├── alarm_detector.py
│   ├── audio_capture.py
│   ├── audio_preprocessing.py
│   ├── feature_extraction.py
│   └── templates.py
├── interface/
│   ├── alert_history.py
│   ├── dashboard.py
│   └── notification.py
├── server/
│   ├── alert_manager.py
│   ├── device_registry.py
│   ├── http_handler.py
│   └── http_server.py
├── sounds/
│   ├── reference/
│   └── test/
├── tests/
├── tools/
├── requirements.txt
├── Makefile
└── README.md
```

## 6. Requirements

- Python 3
- pip
- Microphone for live monitoring (optional when using WAV files)
- Three computers connected to the same Wi-Fi/LAN for a multi-computer demonstration
- Tkinter support for the receiver dashboard

## 7. Installation

Clone the repository:

```bash
git clone https://github.com/hananzamri/alertNet.git
cd alertNet
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

For Linux systems, if audio input is unavailable, install PortAudio:

```bash
sudo apt install libportaudio2
```

## 8. Running AlertNet

The default server port is **8081**.

### Step 1: Start the central server (Computer B)

```bash
python -m server.http_server
```

The server listens on `0.0.0.0:8081`, allowing clients on the same network to connect.

Find the server computer's local IP address. On macOS:

```bash
ipconfig getifaddr en0
```

Use this IP address when starting the clients on other computers.

### Step 2: Start the monitoring client (Computer A)

For live microphone monitoring:

```bash
python -m client.monitor --server SERVER_IP --port 8081 --device DEVICE_A
```

To analyse a WAV file:

```bash
python -m client.monitor --server SERVER_IP --port 8081 --device DEVICE_A --wav sounds/reference/fire_alarm.wav
```

To process a WAV file in real time:

```bash
python -m client.monitor --server SERVER_IP --port 8081 --device DEVICE_A --wav sounds/reference/fire_alarm.wav --realtime
```

Replace `SERVER_IP` with the central server's LAN IP address.

### Step 3: Start the receiver client (Computer C)

```bash
python -m client.receiver --server SERVER_IP --port 8081 --device DEVICE_C
```

The receiver registers with the server and checks for new events every second. Incoming alerts are displayed on the dashboard.

### Local testing on one computer

Start the server in the first terminal:

```bash
python -m server.http_server
```

Start the receiver in the second terminal:

```bash
python -m client.receiver --server 127.0.0.1 --port 8081 --device DEVICE_C
```

Start the monitoring client in the third terminal:

```bash
python -m client.monitor --server 127.0.0.1 --port 8081 --device DEVICE_A --wav sounds/reference/fire_alarm.wav
```

### Receiver demonstration without a server

The receiver supports a demonstration mode with simulated data:

```bash
python -m client.receiver --dry-run
```

This mode does not test actual network communication.

## 9. HTTP API

The central server provides the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/status` | Check server status and registered device count |
| POST | `/register` | Register a monitoring or receiver device |
| POST | `/alerts` | Submit a detected alarm |
| GET | `/events?after=0` | Retrieve events after a given event ID |
| POST | `/alerts/acknowledge` | Acknowledge an active alert |
| POST | `/alerts/resolve` | Resolve an acknowledged alert |

Requests and responses use JSON.

### Alert Lifecycle

```text
ACTIVE
   |
   v
ACKNOWLEDGED
   |
   v
RESOLVED
```

Registered monitoring devices can submit alerts. Registered receiver devices can acknowledge and resolve alerts.

## 10. Testing

Run the unit tests:

```bash
python -m pytest -v
```

Run the HTTP integration tests:

```bash
python -m tools.test_http_client
```

## 11. Team Members and Contributions

| Member | Name | Student ID | Main Contribution |
|---|---|---|---|
| Member 1 | Nurmirzaev Sodikjon | 25013495 | Audio detection, alarm classification, microphone and WAV input processing |
| Member 2 | Nur Hanan binti Mohammad Zamri | 25013519 | Networking architecture, TCP socket communication, HTTP server, device registration, alert and event management, integration and testing |
| Member 3 | Atakhanov Usmonbek | 25014226 | Receiver client, dashboard interface, alert history and notification system |

### Member 1 – Audio Detection

- Developed the audio processing and alarm detection components.
- Implemented detection of predefined warning sounds.
- Supported microphone input and WAV-file processing.
- Integrated detected alarm information with the monitoring workflow.

### Member 2 – Networking and Central Server

Responsible for the networking infrastructure and communication between the monitoring client, central server and receiver client.

**1. Network Architecture and Communication**
- Designed and implemented the client-server communication using TCP sockets and HTTP/1.1.
- Used Python's built-in `socket` library to establish network connections without relying on web frameworks such as Flask or FastAPI.
- Implemented JSON-based request and response communication.
- Configured the server to listen on `0.0.0.0:8081` so that devices connected to the same Wi-Fi or LAN could communicate with it.
- Implemented concurrent client handling using Python threading.

**2. HTTP Server and Request Handling**
- Developed the central HTTP server in `server/http_server.py`.
- Implemented HTTP request parsing and JSON response handling in `server/http_handler.py`.
- Handled HTTP methods, request paths, headers and request bodies.
- Implemented request validation, content-length handling and error responses.
- Used a connection-per-request approach with `Connection: close`.

**3. Device Registration and Management**
- Developed `server/device_registry.py` to register and manage connected devices.
- Implemented device roles for monitoring clients (`MONITOR`) and receiver clients (`RECEIVER`).
- Added device lookup and registered-device information management.
- Enforced role-based permissions for alert submission and alert management operations.

**4. Alert and Event Management**
- Developed `server/alert_manager.py` to manage alerts and their lifecycle.
- Implemented alert creation, retrieval, acknowledgement and resolution.
- Supported the alarm categories `FIRE_ALARM`, `SECURITY_ALARM` and `GENERAL_WARNING`.
- Implemented alert statuses: `ACTIVE`, `ACKNOWLEDGED` and `RESOLVED`.
- Generated sequential event IDs to track alert-related updates.
- Implemented event retrieval using an event cursor so receiver clients can request updates without repeatedly processing the entire event history.
- Added thread-safe handling for shared alert and event data.

**5. Client-Server Integration**
- Developed `client/http_client.py` as the networking client for sending HTTP requests to the central server.
- Implemented client methods for device registration, alert submission, status checking, event retrieval, acknowledgement and resolution.
- Integrated the HTTP client with the monitoring workflow so detected alarms can be sent to the central server.
- Supported communication between computers over the same local network.
- Enabled receiver clients to retrieve event updates through the server's HTTP API.

**6. Testing and Verification**
- Developed and ran HTTP integration tests covering server status, device registration, alert submission, event retrieval, acknowledgement and resolution.
- Ran the project's automated test suite using Pytest.
- Tested communication between separate computers connected to the same Wi-Fi/LAN.
- Verified the complete workflow from alarm detection and server notification to receiver acknowledgement and resolution.
- Tested all three supported alarm categories using WAV-file input and live microphone monitoring.

**7. Project Setup and Documentation**
- Maintained the networking development work in the `member-2-networking` Git branch.
- Prepared and updated the project documentation in `README.md`.
- Created the `Makefile` to simplify installation, server startup, client execution and testing commands.
- Updated `.gitignore` to exclude virtual environments, Python cache files and generated files.
- Reviewed and removed unused empty temporary files from the project.

### Member 3 – Receiver and User Interface

- Developed the receiver client and dashboard interface.
- Implemented alert display and alert history.
- Added notification functionality.
- Implemented the user interface for acknowledging and resolving alerts.
- Integrated receiver-side operations with the central server.
