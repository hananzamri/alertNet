
from server.device_registry import DeviceRegistry


def test_register_monitor():

    registry = DeviceRegistry()

    result = registry.register_device(
        "DEVICE_A",
        "MONITOR"
    )

    assert result["success"] is True
    assert result["device"]["role"] == "MONITOR"


def test_register_receiver():

    registry = DeviceRegistry()

    result = registry.register_device(
        "DEVICE_B",
        "RECEIVER"
    )

    assert result["success"] is True


def test_invalid_role():

    registry = DeviceRegistry()

    result = registry.register_device(
        "DEVICE_A",
        "UNKNOWN"
    )

    assert result["success"] is False


def test_get_all_devices():

    registry = DeviceRegistry()

    registry.register_device("DEVICE_A", "MONITOR")
    registry.register_device("DEVICE_B", "RECEIVER")

    devices = registry.get_all_devices()

    assert len(devices) == 2
