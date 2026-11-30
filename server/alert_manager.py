
import threading
import uuid
from datetime import datetime, timezone


class AlertManager:

    VALID_ALARM_TYPES = {
        "FIRE_ALARM",
        "SECURITY_ALARM",
        "GENERAL_WARNING"
    }

    def __init__(self):
        self.alerts = {}
        self.events = []
        self.next_event_id = 1
        self.lock = threading.Lock()

    def _current_time(self):
        return datetime.now(timezone.utc).isoformat()

    def _record_event(self, event_type, alert):
        """Add an event whenever an alert is created or updated."""

        event = {
            "event_id": self.next_event_id,
            "event_type": event_type,
            "timestamp": self._current_time(),
            "alert": alert.copy()
        }

        self.events.append(event)
        self.next_event_id += 1

    def create_alert(
        self,
        device_id,
        alarm_type,
        confidence,
        timestamp=None
    ):
        """Create a new alert received from a monitoring device."""

        if not isinstance(device_id, str) or not device_id.strip():
            return {
                "success": False,
                "message": "Invalid device ID"
            }

        if not isinstance(alarm_type, str):
            return {
                "success": False,
                "message": "Invalid alarm type"
            }

        alarm_type = alarm_type.strip().upper()

        if alarm_type not in self.VALID_ALARM_TYPES:
            return {
                "success": False,
                "message": "Unsupported alarm type"
            }

        if (
            isinstance(confidence, bool)
            or not isinstance(confidence, (int, float))
            or not 0 <= confidence <= 1
        ):
            return {
                "success": False,
                "message": "Confidence must be between 0 and 1"
            }

        if timestamp is not None and not isinstance(timestamp, str):
            return {
                "success": False,
                "message": "Invalid timestamp"
            }

        alert = {
            "alert_id": str(uuid.uuid4()),
            "device_id": device_id.strip(),
            "alarm_type": alarm_type,
            "confidence": float(confidence),
            "timestamp": timestamp or self._current_time(),
            "status": "ACTIVE",
            "acknowledged_by": None,
            "resolved_by": None
        }

        with self.lock:
            self.alerts[alert["alert_id"]] = alert
            self._record_event("ALERT_CREATED", alert)

        return {
            "success": True,
            "message": "Alert created successfully",
            "alert": alert.copy()
        }

    def acknowledge_alert(self, alert_id, device_id):
        """Mark an active alert as acknowledged by a receiver."""

        with self.lock:
            alert = self.alerts.get(alert_id)

            if alert is None:
                return {
                    "success": False,
                    "message": "Alert not found"
                }

            if alert["status"] != "ACTIVE":
                return {
                    "success": False,
                    "message": "Only active alerts can be acknowledged"
                }

            if not isinstance(device_id, str) or not device_id.strip():
                return {
                    "success": False,
                    "message": "Invalid receiver device ID"
                }

            alert["status"] = "ACKNOWLEDGED"
            alert["acknowledged_by"] = device_id.strip()

            self._record_event("ALERT_ACKNOWLEDGED", alert)

            return {
                "success": True,
                "message": "Alert acknowledged successfully",
                "alert": alert.copy()
            }

    def resolve_alert(self, alert_id, device_id):
        """Mark an acknowledged alert as resolved."""

        with self.lock:
            alert = self.alerts.get(alert_id)

            if alert is None:
                return {
                    "success": False,
                    "message": "Alert not found"
                }

            if alert["status"] != "ACKNOWLEDGED":
                return {
                    "success": False,
                    "message": "Only acknowledged alerts can be resolved"
                }

            if not isinstance(device_id, str) or not device_id.strip():
                return {
                    "success": False,
                    "message": "Invalid receiver device ID"
                }

            alert["status"] = "RESOLVED"
            alert["resolved_by"] = device_id.strip()

            self._record_event("ALERT_RESOLVED", alert)

            return {
                "success": True,
                "message": "Alert resolved successfully",
                "alert": alert.copy()
            }

    def get_alert(self, alert_id):
        """Return one alert by its unique ID."""

        with self.lock:
            alert = self.alerts.get(alert_id)

            if alert is None:
                return None

            return alert.copy()

    def get_all_alerts(self):
        """Return all alerts."""

        with self.lock:
            return [
                alert.copy()
                for alert in self.alerts.values()
            ]

    def get_events(self, after_event_id=0):
        """Return events newer than the receiver's event cursor."""

        if (
            isinstance(after_event_id, bool)
            or not isinstance(after_event_id, int)
            or after_event_id < 0
        ):
            return {
                "success": False,
                "message": "Invalid event cursor"
            }

        with self.lock:
            new_events = [
                event.copy()
                for event in self.events
                if event["event_id"] > after_event_id
            ]

            return {
                "success": True,
                "events": new_events,
                "next_cursor": (
                    self.next_event_id - 1
                )
            }
