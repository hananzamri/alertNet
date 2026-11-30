
import threading
from datetime import datetime, timezone


class DeviceRegistry:

    VALID_ROLES = {"MONITOR", "RECEIVER"}

    def __init__(self):
        self.devices = {}
        self.lock = threading.Lock()

    def register_device(self, device_id, role):

        if not isinstance(device_id, str) or not device_id.strip():
            return {
                "success": False,
                "message": "Invalid device ID"
            }

        if role not in self.VALID_ROLES:
            return {
                "success": False,
                "message": "Invalid device role"
            }

        device_id = device_id.strip()

        with self.lock:

            self.devices[device_id] = {
                "device_id": device_id,
                "role": role,
                "status": "ONLINE",
                "registered_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

        return {
            "success": True,
            "message": "Device registered successfully",
            "device": self.devices[device_id].copy()
        }

    def get_device(self, device_id):

        with self.lock:
            device = self.devices.get(device_id)

            if device is None:
                return None

            return device.copy()

    def get_all_devices(self):

        with self.lock:
            return [
                device.copy()
                for device in self.devices.values()
            ]

    def get_device_count(self):

        with self.lock:
            return len(self.devices)
