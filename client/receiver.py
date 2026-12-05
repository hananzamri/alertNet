"""
Receiving client for AlertNet (Member 3) - Computer B and Computer C.

Connects the dashboard with the server using Member 2's HTTPClient:
  * a background thread registers the device and asks the server for new
    events every second (HTTP polling, GET /events)
  * the thread never touches the window; it puts results into a queue
  * the window (main thread) reads the queue every 200 ms with root.after()
  * Acknowledge / Resolve buttons send POST requests in a short thread

Usage:
    python -m client.receiver --server 192.168.1.10 --device DEVICE_C
    python -m client.receiver --dry-run       # no server needed (demo data)
"""

import argparse
import queue
import threading
import time
import tkinter as tk
from datetime import datetime, timezone
from tkinter import messagebox

from interface.alert_history import AlertHistory
from interface.dashboard import Dashboard

POLL_INTERVAL = 1.0     # seconds between GET /events requests
QUEUE_INTERVAL = 200    # milliseconds between checks of the queue


def event_to_alert(event):
    """
    The server sends events like:
        {"event_id": 3, "event_type": "ALERT_CREATED",
         "timestamp": "...", "alert": {...}}
    Build the simple flat alert dictionary that the dashboard uses.
    """
    alert = event["alert"]

    return {
        "alert_id": alert["alert_id"],
        "alarm_type": alert["alarm_type"],
        "source_device": alert["device_id"],
        "confidence": alert["confidence"],
        "timestamp": alert["timestamp"],
        "status": alert["status"],
        "acknowledged_by": alert.get("acknowledged_by") or ""
    }


class Receiver:

    def __init__(self, root, client, device_id):
        self.root = root
        self.client = client            # HTTPClient (or DryRunClient)
        self.device_id = device_id

        self.history = AlertHistory()
        self.messages = queue.Queue()   # background thread -> window
        self.last_event_id = 0
        self.running = False

        self.dashboard = Dashboard(
            root, device_id, "RECEIVER", self.acknowledge, self.resolve
        )
        self.dashboard.update_connection_status("RECONNECTING")

    def start(self):
        self.running = True
        threading.Thread(target=self._poll_loop, daemon=True).start()
        self.root.after(QUEUE_INTERVAL, self._check_queue)

    def stop(self):
        self.running = False

    # ---------------------------------------------- background thread --
    def _poll_loop(self):
        failures = 0
        registered = False

        while self.running:
            try:
                if not registered:
                    response = self.client.register_device(
                        self.device_id, "RECEIVER"
                    )
                    if response["status_code"] != 201:
                        raise RuntimeError("registration failed")
                    registered = True

                response = self.client.get_events(self.last_event_id)
                if response["status_code"] != 200:
                    raise RuntimeError("server returned an error")

                alerts = []
                for event in response["data"]["events"]:
                    self.last_event_id = max(
                        self.last_event_id, event["event_id"]
                    )
                    alerts.append(event_to_alert(event))

                failures = 0
                self.messages.put(("status", "CONNECTED"))
                if alerts:
                    self.messages.put(("alerts", alerts))

            except Exception:   # network problems must not stop polling
                failures += 1
                registered = False  # register again when the server is back
                if failures >= 3:
                    self.messages.put(("status", "DISCONNECTED"))
                else:
                    self.messages.put(("status", "RECONNECTING"))

            time.sleep(POLL_INTERVAL)

    # -------------------------------------------------- window thread --
    def _check_queue(self):
        while True:
            try:
                kind, data = self.messages.get_nowait()
            except queue.Empty:
                break

            if kind == "status":
                self.dashboard.update_connection_status(data)
            elif kind == "alerts":
                self._handle_alerts(data)
            elif kind == "error":
                messagebox.showerror("AlertNet", data)

        if self.running:
            self.root.after(QUEUE_INTERVAL, self._check_queue)

    def _handle_alerts(self, alerts):
        new_ids = []
        old_ids = []

        # 1. update the stored data
        for data in alerts:
            alert_id = data["alert_id"]

            if self.history.has(alert_id):
                self.history.update_status(
                    alert_id, data["status"], data["acknowledged_by"]
                )
                if alert_id not in old_ids and alert_id not in new_ids:
                    old_ids.append(alert_id)
            else:
                self.history.add(data)
                new_ids.append(alert_id)

        # 2. update the window
        for alert_id in new_ids:
            alert = self.history.get(alert_id)
            if alert["status"] != "RESOLVED":
                self.dashboard.show_alert(alert)

        for alert_id in old_ids:
            alert = self.history.get(alert_id)
            self.dashboard.update_alert_status(
                alert_id, alert["status"], alert["acknowledged_by"]
            )

        self.dashboard.show_history(self.history.get_all())

    # --------------------------------------------------- user actions --
    # The request runs in its own thread so the window never freezes.
    # The window is updated by the next poll, which brings the new status.
    def acknowledge(self, alert_id):
        threading.Thread(
            target=self._send_action,
            args=("acknowledge", alert_id),
            daemon=True
        ).start()

    def resolve(self, alert_id):
        threading.Thread(
            target=self._send_action,
            args=("resolve", alert_id),
            daemon=True
        ).start()

    def _send_action(self, action, alert_id):
        try:
            if action == "acknowledge":
                response = self.client.acknowledge_alert(
                    alert_id, self.device_id
                )
            else:
                response = self.client.resolve_alert(
                    alert_id, self.device_id
                )

            # 200 = it worked, 400/403 = the server refused (show why)
            if response["status_code"] != 200:
                data = response["data"]
                message = (
                    data.get("message") or data.get("error")
                    or "Unknown error"
                )
                self.messages.put(("error", message))

        except Exception:
            self.messages.put(
                ("error", f"Could not send '{action}' to the server.")
            )


class DryRunClient:
    """
    Stand-in for HTTPClient while the server is not ready (--dry-run).

    Same methods and same answers as HTTPClient, but everything stays in
    memory. After 3 s it creates a FIRE_ALARM, after 12 s a SECURITY_ALARM.
    """

    def __init__(self):
        self.start_time = time.time()
        self.events = []
        self.alerts = {}
        self.fire_created = False
        self.security_created = False

    def _answer(self, status_code, data):
        return {"status_code": status_code, "headers": {}, "data": data}

    def _now(self):
        return datetime.now(timezone.utc).isoformat()

    def _add_event(self, event_type, alert):
        self.events.append({
            "event_id": len(self.events) + 1,
            "event_type": event_type,
            "timestamp": self._now(),
            "alert": alert.copy()
        })

    def _create_alert(self, alarm_type):
        alert = {
            "alert_id": f"F000000{len(self.alerts) + 1}",
            "device_id": "DEVICE_A",
            "alarm_type": alarm_type,
            "confidence": 0.95,
            "timestamp": self._now(),
            "status": "ACTIVE",
            "acknowledged_by": None,
            "resolved_by": None
        }
        self.alerts[alert["alert_id"]] = alert
        self._add_event("ALERT_CREATED", alert)

    def register_device(self, device_id, role):
        return self._answer(201, {"success": True})

    def get_events(self, after_event_id=0):
        seconds = time.time() - self.start_time

        if seconds >= 3 and not self.fire_created:
            self._create_alert("FIRE_ALARM")
            self.fire_created = True

        if seconds >= 12 and not self.security_created:
            self._create_alert("SECURITY_ALARM")
            self.security_created = True

        new_events = [
            event for event in self.events
            if event["event_id"] > after_event_id
        ]
        return self._answer(200, {"success": True, "events": new_events})

    def acknowledge_alert(self, alert_id, device_id):
        alert = self.alerts.get(alert_id)

        if alert is None:
            return self._answer(
                400, {"success": False, "message": "Alert not found"}
            )
        if alert["status"] != "ACTIVE":
            return self._answer(400, {
                "success": False,
                "message": "Only active alerts can be acknowledged"
            })

        alert["status"] = "ACKNOWLEDGED"
        alert["acknowledged_by"] = device_id
        self._add_event("ALERT_ACKNOWLEDGED", alert)
        return self._answer(200, {"success": True})

    def resolve_alert(self, alert_id, device_id):
        alert = self.alerts.get(alert_id)

        if alert is None:
            return self._answer(
                400, {"success": False, "message": "Alert not found"}
            )
        if alert["status"] != "ACKNOWLEDGED":
            return self._answer(400, {
                "success": False,
                "message": "Only acknowledged alerts can be resolved"
            })

        alert["status"] = "RESOLVED"
        alert["resolved_by"] = device_id
        self._add_event("ALERT_RESOLVED", alert)
        return self._answer(200, {"success": True})


def make_client(args):
    if args.dry_run:
        return DryRunClient()

    from client.http_client import HTTPClient
    return HTTPClient(args.server, args.port)


def main():
    parser = argparse.ArgumentParser(description="AlertNet receiving client")
    parser.add_argument("--server", default="127.0.0.1",
                        help="IP address of Computer B (HTTP server)")
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--device", default="DEVICE_C",
                        help="device ID, e.g. DEVICE_B or DEVICE_C")
    parser.add_argument("--dry-run", action="store_true",
                        help="use demo data instead of a real server")
    args = parser.parse_args()

    root = tk.Tk()
    receiver = Receiver(root, make_client(args), args.device)
    receiver.start()

    def on_close():
        receiver.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
