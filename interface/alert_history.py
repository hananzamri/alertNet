"""
Alert history for AlertNet (Member 3).


    {
        "alert_id": "...",
        "alarm_type": "FIRE_ALARM",
        "source_device": "DEVICE_A",
        "confidence": 0.95,
        "timestamp": "2026-12-04 10:30:00",
        "status": "ACTIVE",            # ACTIVE / ACKNOWLEDGED / RESOLVED
        "acknowledged_by": ""
    }
"""

from datetime import datetime


def format_time(text):

    try:
        moment = datetime.fromisoformat(text)
        return moment.astimezone().strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return str(text)


class AlertHistory:

    def __init__(self):
        self.alerts = {}    # alert_id -> alert
        self.order = []     # alert IDs in the order they were received

    def has(self, alert_id):
        return alert_id in self.alerts

    def get(self, alert_id):
        return self.alerts.get(alert_id)

    def add(self, data):
        """Create a new alert from a dictionary and store it."""
        if data.get("timestamp"):
            timestamp = format_time(data["timestamp"])
        else:
            # No time from the server: use the time we received the alert.
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        alert = {
            "alert_id": data["alert_id"],
            "alarm_type": data.get("alarm_type", "UNKNOWN"),
            "source_device": data.get("source_device", "?"),
            "confidence": data.get("confidence", 0),
            "timestamp": timestamp,
            "status": data.get("status", "ACTIVE"),
            "acknowledged_by": data.get("acknowledged_by") or ""
        }

        self.alerts[alert["alert_id"]] = alert
        self.order.append(alert["alert_id"])

        return alert

    def update_status(self, alert_id, status, acknowledged_by=None):
        """Change the status of an alert that is already stored."""
        alert = self.alerts[alert_id]
        alert["status"] = status

        if acknowledged_by:
            alert["acknowledged_by"] = acknowledged_by

    def get_all(self):
        """Return all alerts, newest first."""
        return [self.alerts[alert_id] for alert_id in reversed(self.order)]
